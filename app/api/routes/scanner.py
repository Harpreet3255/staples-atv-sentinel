from fastapi import APIRouter, HTTPException
from app.models.scan import ScanRequest
from app.models.product import ProductData
from app.services.browser_agent import BrowserAgentService

router = APIRouter()
agent_service = BrowserAgentService()

@router.post("/scans", response_model=ProductData)
async def process_scan(request: ScanRequest):
    """
    Receive a UPC scan and trigger the browser agent to scrape Staples.ca
    for product details, ESP, and high-margin attachments.
    """
    try:
        # Trigger the browser agent
        product_data = await agent_service.run_scrape(request.upc)
        return product_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
