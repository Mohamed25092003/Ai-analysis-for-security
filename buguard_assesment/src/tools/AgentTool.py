from langchain_core.tools import tool
import httpx
from helpers.Config import get_settings

settings = get_settings()
BASE_URL = settings.BASE_URL

@tool
def query_assets(query: str) -> dict:
    """Search and filter assets using natural language. Returns matching assets."""
    with httpx.Client(timeout=60.0) as client:
        response = client.get(f"{BASE_URL}/query", params={"query": query})
        return response.json()

@tool
def risk_assessment(query: str = None, assets: list = None) -> dict:
    """Calculate risk score. Pass either a natural language query to find assets first, or a list of assets directly."""
    with httpx.Client(timeout=60.0) as client:
        # If no assets provided, find them by query first
        if not assets and query:
            query_response = client.get(f"{BASE_URL}/query", params={"query": query})
            assets = query_response.json().get("filtered_data", [])

        if not assets:
            return {"error": "No assets found or provided for risk assessment"}

        response = client.post(f"{BASE_URL}/risk", json=assets)
        return response.json()


@tool
def enrich_assets() -> dict:
    """Enrich all assets in the DB with additional metadata like environment, criticality, and technology stack."""
    with httpx.Client(timeout=60.0) as client:
        response = client.post(f"{BASE_URL}/enrich")
        return response.json()


@tool
def generate_report(assets: list = None) -> dict:
    """Generate a full security report. Pass a list of assets or leave empty to report on all stored assets."""
    with httpx.Client(timeout=60.0) as client:
        response = client.post(f"{BASE_URL}/report_generation", json=assets if assets else None)
        return response.json()