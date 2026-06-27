from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import datetime

class AgentRequest(BaseModel):
    query: str
    assets: Optional[list] = None