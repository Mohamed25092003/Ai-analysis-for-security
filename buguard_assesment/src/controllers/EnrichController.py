from controllers.BaseController import BaseController
from models.schemas.EnrichSchema import EnrichSchema
from models.enums.SystemPrompts import SystemPrompts
from models.enums.ModelParam import ModelParam
from models.db.AssetModel import Asset
import json
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
import re


class EnrichController(BaseController):
    def __init__(self):
        super().__init__()

    def create_schema(self) -> str:
        return json.dumps(EnrichSchema.model_json_schema(), indent=2, ensure_ascii=False)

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

    def build_user_prompt(self, asset: dict) -> str:
        asset_text = json.dumps(asset, indent=2)
        schema_json = self.create_schema()
        return f"""Analyze this asset and enrich its metadata by inferring missing fields.

Asset:
{asset_text}

Schema:
{schema_json}

Instructions:
1. Infer the environment from tags, value, or metadata hints (prod, staging, dev, unknown)
2. Identify the asset category based on type, value, banner, or metadata
3. Determine criticality based on exposure, environment, and asset type
4. Infer OS and technology stack from banner or metadata if available
5. Summarize any risk hints found in the asset
6. Only infer what is reasonably determinable — use "unknown" for unknown fields
7. Return ONLY the enriched fields from the schema — do NOT return the full asset
8. Return ONLY a valid JSON object — no explanation, no markdown
```json"""

    def get_enriched_data(self, assets: list) -> list:
        results = []

        prompt = ChatPromptTemplate.from_messages([
            ("system", SystemPrompts.ENRICH_PROMPT.value),
            ("user", "{input}")
        ])

        chain = prompt | self.llm | JsonOutputParser()

        for asset in assets:
            try:
                user_message = self.build_user_prompt(asset)
                parsed = chain.invoke({"input": user_message})

                if "enriched_data" in parsed:
                    parsed = parsed["enriched_data"]

                # Merge enriched fields into asset metadata
                asset["metadata"] = {**asset.get("metadata", {}), **parsed}
                results.append(asset)

            except Exception as e:
                print(f"Enrichment failed for asset {asset.get('id')}: {e}")
                results.append(asset)  # return original if enrichment fails

        return results


    def update_assets(self, assets: list) -> dict:
        db = self.db
        updated = 0
        try:
            for asset in assets:
                existing = db.query(Asset).filter(Asset.id == asset["id"]).first()
                if existing:
                    existing.asset_meta = asset.get("metadata", {})
                    updated += 1
            db.commit()
        except Exception as e:
            db.rollback()
            raise e
        finally:
            db.close()
        return {"updated": updated}
