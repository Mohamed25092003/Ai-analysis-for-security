from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import datetime

class QuerySchema(BaseModel):
    id:Optional[str] = Field(..., description="Unique identifier for the data if mentioned, otherwise null")
    type:Optional[Literal["domain", "subdomain","ip_address", "service","certificate","technology"]]  = Field(..., description="Type of the data if mentioned, otherwise null")
    value: Optional[str] = Field(..., description="Value of the data type if mentioned, otherwise null")
    status:Optional[Literal["active", "stale", "archived"]] = Field(..., description="Status of the data if inferable, otherwise null")
    source: Optional[str] = Field(..., description="Source of the data")
    first_seen: Optional[Optional[datetime.datetime]] = Field(None, description="Timestamp when the data was first seen if mentioned, otherwise null")
    last_seen: Optional[Optional[datetime.datetime]] = Field(None, description="Timestamp when the data was last seen if mentioned, otherwise null")
    tags: Optional[Optional[List[str]]] = Field(None, description="List of tags associated with the data if mentioned, otherwise null")
    metadata:Optional[Optional[dict]] = Field(None, description="Additional metadata related to the data")