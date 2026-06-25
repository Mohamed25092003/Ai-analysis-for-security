from controllers.BaseController import BaseController
import ipaddress
import json 
import re
from datetime import datetime, timedelta
from models.enums.RuleBasedScores import RuleBasedScores
from models.enums.SystemPrompts import SystemPrompts
from models.enums.ModelParam import ModelParam
from models.db.AssetModel import Asset
import datetime
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

class ReportController(BaseController):
    def __init__(self):
        super().__init__()
    def create_schema(self,schema_report) :
         schema_json = json.dumps(schema_report.schema(), indent=2, ensure_ascii=False)
         return schema_json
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
    def build_user_prompt(self, assets, risk_score, schema_json) :
        assets_text = json.dumps(assets, indent=2)
        risk_text = json.dumps(risk_score, indent=2)

        prompt = f"""Generate a comprehensive security report for the following assets and their risk scores.

    Assets:
    {assets_text}

    Risk Scores:
    {risk_text}

    Schema:
    {schema_json}

    Instructions:
    1. Write a high-level summary of the asset inventory and overall risk posture
    2. List all critical findings across all assets
    3. Count assets grouped by type, status, and risk level
    4. List asset IDs with high or critical risk
    5. Provide actionable recommendations based on the findings
    6. Only use data explicitly present in the assets and risk scores — do not invent findings
    7. Return ONLY a valid JSON object matching the schema exactly — no explanation, no markdown

    Report (JSON only):
    ```json"""
        return prompt
    def generate_report(self, assets: list, risk_score: list, schema) -> dict:
        user_message = self.build_user_prompt(assets, risk_score, schema)

        prompt = ChatPromptTemplate.from_messages([
            ("system", SystemPrompts.REPORT_PROMPT.value),
            ("user", "{input}")
        ])

        chain = prompt | self.llm | JsonOutputParser()

        parsed = chain.invoke({"input": user_message})

        if "report" in parsed:
            parsed = parsed["report"]

        parsed["generated_at"] = datetime.datetime.utcnow().isoformat()
        parsed["total_assets"] = len(assets)

        return parsed

