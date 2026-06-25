from sqlalchemy import Column, String, DateTime, JSON
from datetime import datetime
from helpers.Database import Base

class Asset(Base):
    __tablename__ = "assets"

    id          = Column(String, primary_key=True)
    type        = Column(String, nullable=False)
    value       = Column(String, nullable=False)
    status      = Column(String, default="active")
    source      = Column(String, nullable=True)
    first_seen  = Column(DateTime, default=datetime.utcnow)
    last_seen   = Column(DateTime, default=datetime.utcnow)
    tags        = Column(JSON, default=[])
    asset_meta  = Column("metadata", JSON, default={}) 