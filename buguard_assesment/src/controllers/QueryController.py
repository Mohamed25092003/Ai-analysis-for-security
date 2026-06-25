from controllers.BaseController import BaseController
import ipaddress
import json 
from models.enums.SystemPrompts import SystemPrompts
from models.enums.ModelParam import ModelParam
from models.schemas import QuerySchema
from models.db.AssetModel import Asset
import re
from datetime import datetime
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

class QueryController(BaseController):
    def __init__(self):
        super().__init__()

    def create_schema(self,schema_query) -> str:
         schema_json = json.dumps(schema_query.schema(), indent=2, ensure_ascii=False)
         return schema_json

    def build_user_prompt(self,raw_input: str, schema_json: str) -> str:
        return f"""## Raw Asset Data:
    {raw_input.strip()}

    ## Pydantic Schema:
    {schema_json}

    ## Instructions:
    1. Identify the asset type (domain, subdomain, ip_address, service, certificate, technology)
    2. Extract and normalize the value to its canonical form
    3. Determine status if inferable, otherwise null
    4. Fill all schema fields from the input only — do not invent missing data, use null
    5. Return ONLY a valid JSON object — no explanation, no markdown

    ## Extracted Asset Details (JSON only):
    ```json"""

    def get_structured_data(self, query: str, schema_json) -> QuerySchema | None:
        user_message = self.build_user_prompt(query, schema_json)

        prompt = ChatPromptTemplate.from_messages([
            ("system", SystemPrompts.QUERY_PROMPT.value),
            ("user", "{input}")
        ])

        chain = prompt | self.llm | JsonOutputParser()

        parsed = chain.invoke({"input": user_message})

        if "structured_data" in parsed:
            parsed = parsed["structured_data"]

        return parsed
    def load_assets(self) -> list:
        db = self.db
        try:
            assets = db.query(Asset).all()
            return [
                {
                    "id": a.id,
                    "type": a.type,
                    "value": a.value,
                    "status": a.status,
                    "source": a.source,
                    "tags": a.tags,
                    "metadata": a.asset_meta,
                    "first_seen": a.first_seen.isoformat() if a.first_seen else None,
                    "last_seen": a.last_seen.isoformat() if a.last_seen else None,
                }
                for a in assets
            ]
        finally:
            db.close()

    def search_assets(self,filters: dict) -> list:
        assets = self.load_assets()
        
        results = []
        for asset in assets:
            if filters.get("id") and asset.get("id") != filters["id"]:
                continue
            if filters.get("type") and asset.get("type") != filters["type"]:
                continue
            if filters.get("status") and asset.get("status") != filters["status"]:
                continue
            if filters.get("value") and filters["value"].lower() not in asset.get("value", "").lower():
                continue
            if filters.get("source") and asset.get("source") != filters["source"]:
                continue
            if filters.get("tags"):
                if not all(tag in asset.get("tags", []) for tag in filters["tags"]):
                    continue
            expires = asset.get("metadata", {}).get("expires")
            if expires and datetime.fromisoformat(expires) < datetime.utcnow():
                asset["expired"] = True


            results.append(asset)

    # if query is about expired certs, filter only expired ones
            if "expir" in str(filters).lower() or filters.get("type") == "certificate":
              results = [a for a in results if a.get("expired")]

        
        return results