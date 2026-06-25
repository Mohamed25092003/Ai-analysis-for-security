from pydantic import BaseModel, Field
from typing import List, Optional, Literal
import datetime

class EnrichSchema(BaseModel):
    environment: Optional[Literal["prod", "staging", "dev", "unknown"]] = Field(
        default_factory=lambda: "unknown", description="Inferred environment from tags, value, or metadata hints"
    )
    category: Optional[str] = Field(
        default_factory=lambda: "unknown", description="Asset category e.g. api gateway, web server, database, cdn, firewall"
    )
    criticality: Optional[Literal["critical", "high", "medium", "low"]] = Field(
        default_factory=lambda: "unknown", description="Asset criticality based on exposure, type, and environment"
    )
    os: Optional[str] = Field(
        default_factory=lambda: "unknown", description="Operating system inferred from banner or metadata e.g. Linux, Windows"
    )
    technology_stack: Optional[str] = Field(
        default_factory=lambda: "unknown", description="Technology inferred from banner or metadata e.g. nginx, apache, nodejs"
    )
    risk_hints: Optional[str] = Field(
        None, description="Short summary of risk indicators found in the asset e.g. exposed to internet, outdated version"
    )