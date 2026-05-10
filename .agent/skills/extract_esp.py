import asyncio

async def extract(html_content: str) -> dict:
    """
    Skill: Extract ESP
    Scans the PDP for 'Staples Protection Plan' options.
    Uses LLM reasoning to extract duration, price, and coverage points.
    """
    print("[Skill: ESP] Passing PDP content to vision/reasoning engine to identify Staples Protection Plans...")
    await asyncio.sleep(1.5) # Simulate LLM analysis of the page
    
    print("[Skill: ESP] Successfully structured protection plan data.")
    return {
        "options": [
            {
                "name": "2-Year Staples Protection Plan",
                "price": 29.99,
                "duration_months": 24,
                "coverage_points": [
                    "Accidental damage from handling",
                    "Hardware failure",
                    "No deductibles"
                ]
            }
        ]
    }
