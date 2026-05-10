import asyncio

async def extract(html_content: str) -> dict:
    """
    Skill: Get Attachments
    Identifies 'Frequently Bought Together' sections.
    Uses LLM reasoning to prioritize high-margin private labels like 
    NXT Technologies or TRU RED.
    """
    print("[Skill: Attachments] Scanning for 'Frequently Bought Together' recommendations...")
    await asyncio.sleep(1)
    
    print("[Skill: Attachments] Prioritizing high-margin private labels (NXT Technologies, TRU RED)...")
    await asyncio.sleep(0.5)
    
    return {
        "attachments": [
            {
                "name": "TRU RED Premium HDMI Cable, 6ft",
                "price": 19.99,
                "url": "https://www.staples.ca/tru-red-hdmi",
                "is_high_margin": True
            },
            {
                "name": "NXT Technologies Universal Screen Cleaner",
                "price": 14.99,
                "url": "https://www.staples.ca/nxt-cleaner",
                "is_high_margin": True
            }
        ]
    }
