from pydantic import BaseModel, Field

class ScanRequest(BaseModel):
    upc: str = Field(..., description="The Universal Product Code scanned from the item", example="718103164478")
