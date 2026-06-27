from fastapi import FastAPI
from routes.bugaurd_import import bugaurd_import
from routes.query import query
from routes.risk import risk
from routes.enrich import enrich
from routes.report_generation import report_generation
from routes.agent import agent_router
from helpers.Database import Base, engine
from models.db.AssetModel import Asset


Base.metadata.create_all(bind=engine)
app=FastAPI()

app.include_router(bugaurd_import)
app.include_router(query)
app.include_router(risk)
app.include_router(enrich)
app.include_router(report_generation)
app.include_router(agent_router)
