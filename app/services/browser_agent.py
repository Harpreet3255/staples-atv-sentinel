import asyncio
import os
import importlib.util
import ollama
from typing import Dict, Any
from app.models.product import ProductData

# In-memory cache for fast repeat scans
_SCAN_CACHE: Dict[str, ProductData] = {}

def load_skill(skill_name: str):
    """Dynamically load an agent skill using relative paths for portability."""
    # Assuming this file is in app/services/, we navigate up and into .agent/skills/
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    skill_path = os.path.join(base_dir, ".agent", "skills", f"{skill_name}.py")
    
    spec = importlib.util.spec_from_file_location(skill_name, skill_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

async def call_ollama_llama3(prompt: str) -> str:
    """
    Integration for local Ollama using llama3 to synthesize the sales pitch.
    Assumes Ollama is running at http://localhost:11434.
    """
    print("[Orchestrator] Calling local Ollama (llama3) to synthesize Sales Pitch...")
    client = ollama.AsyncClient(host='http://localhost:11434')
    system_prompt = """You are a Staples Sales Expert. Your goal is to increase ATV. When I provide product data, you must output:
1. The "Protection" Pitch: A 1-sentence hook to sell the Staples Protection Plan (ESP).
2. The "Bundle" Pitch: Suggest one high-margin NXT Technologies or TRU RED accessory that is CURRENTLY IN STOCK.
3. The "Urgency" Hook: Mention the specific unit count remaining (e.g., Only 3 left!) to close the sale.
Keep the total response under 60 words for easy reading on an iPhone screen."""

    try:
        response = await client.chat(model='llama3', messages=[
            {
                'role': 'system',
                'content': system_prompt,
            },
            {
                'role': 'user',
                'content': prompt,
            },
        ])
        return response['message']['content']
    except Exception as e:
        print(f"[Error] Ollama connection failed: {e}")
        return "• Error: Could not connect to local Ollama instance. Please ensure it is running."

class BrowserAgentService:
    def __init__(self):
        self.scrape_skill = load_skill("scrape_staples_ca")
        self.esp_skill = load_skill("extract_esp")
        self.attachment_skill = load_skill("get_attachments")

    async def run_scrape(self, upc: str) -> ProductData:
        # Check cache
        if upc in _SCAN_CACHE:
            print(f"[Orchestrator] Cache Hit! Returning cached data for UPC: {upc}")
            return _SCAN_CACHE[upc]

        print(f"[Orchestrator] Starting autonomous flow for UPC: {upc}")
        
        # 1. Sequentially run scraping to navigate to PDP
        pdp_data = await self.scrape_skill.run(upc)
        html_content = pdp_data.get("html_content", "")
        base_product = pdp_data.get("product", {})

        # 2. Run ESP and Attachment extraction in parallel
        print("[Orchestrator] Executing ESP and Attachment extraction in parallel...")
        esp_task = self.esp_skill.extract(html_content)
        attachments_task = self.attachment_skill.extract(html_content)
        
        esp_result, attachments_result = await asyncio.gather(esp_task, attachments_task)
        
        # 3. Synthesize Sales Pitch using local Ollama (llama3)
        pitch_prompt = f"""
        Product Data:
        Product: {base_product}
        ESP: {esp_result}
        Attachments: {attachments_result}
        """
        sales_pitch = await call_ollama_llama3(pitch_prompt)

        # 4. Assemble final result
        product_data = ProductData(
            upc=upc,
            product_name=base_product.get("name", f"Product {upc}"),
            current_price=base_product.get("price", 0.0),
            url=base_product.get("url", ""),
            esp_options=esp_result.get("options", []),
            recommended_attachments=attachments_result.get("attachments", []),
            sales_pitch=sales_pitch
        )
        
        # Save to cache
        _SCAN_CACHE[upc] = product_data
        
        return product_data
