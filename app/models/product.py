from pydantic import BaseModel
from typing import List, Optional

class EspPlan(BaseModel):
    name: str
    price: float
    duration_months: int
    coverage_points: List[str] = []

class Attachment(BaseModel):
    name: str
    price: float
    url: Optional[str] = None
    is_high_margin: bool = True

class ProductData(BaseModel):
    upc: str
    product_name: str
    current_price: float
    url: str
    esp_options: List[EspPlan] = []
    recommended_attachments: List[Attachment] = []
    sales_pitch: str = ""
