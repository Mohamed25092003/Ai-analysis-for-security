from pydantic import BaseModel, Field
from typing import Optional, List
import datetime

class ReportSchema(BaseModel):
    title: Optional[str] = Field(None, description="Title of the report")
    generated_at: Optional[datetime.datetime] = Field(default_factory=datetime.datetime.utcnow, description="Timestamp when the report was generated")
    total_assets: Optional[int] = Field(None, description="Total number of assets in the report")
    summary: Optional[str] = Field(None, description="High-level summary of the asset inventory and risk posture")
    critical_findings: Optional[List[str]] = Field(None, description="List of critical findings across all assets")
    recommendations: Optional[List[str]] = Field(None, description="List of recommended actions based on findings")
    assets_by_type: Optional[dict] = Field(None, description="Count of assets grouped by type")
    assets_by_status: Optional[dict] = Field(None, description="Count of assets grouped by status")
    assets_by_risk: Optional[dict] = Field(None, description="Count of assets grouped by risk level")
    high_risk_assets: Optional[List[str]] = Field(None, description="List of asset IDs with high or critical risk")