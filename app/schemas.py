from pydantic import BaseModel
from typing import Optional, List, Any

class StartOrderRequest(BaseModel):
    order_id: int
    customer_id: int
    product_id: int
    form_payload: dict

class JobStatus(BaseModel):
    job_id: int
    status: str
    progress: Optional[int]
    result: Optional[Any]
    error: Optional[str]
