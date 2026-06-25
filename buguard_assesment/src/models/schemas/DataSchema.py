from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import datetime

class DataSchema(BaseModel):
    id: str = Field(..., description="Unique identifier for the data")
    type: Literal["domain", "subdomain","ip_address", "service","certificate","technology"] = Field(..., description="Type of the data")
    value: str = Field(..., description="Value of the data type")
    status:Literal["active", "stale", "archived"] = Field(..., description="Status of the data")
    source: str = Field(..., description="Source of the data")
    first_seen: Optional[datetime.datetime] = Field(default_factory=datetime.datetime.utcnow, description="Timestamp when the data was first seen")
    last_seen: Optional[datetime.datetime] = Field(default_factory=datetime.datetime.utcnow, description="Timestamp when the data was last seen")
    tags: Optional[List[str]] = Field(None, description="List of tags associated with the data")
    metadata: Optional[dict] = Field(None, description="Additional metadata related to the data")