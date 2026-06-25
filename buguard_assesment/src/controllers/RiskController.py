from controllers.BaseController import BaseController
import ipaddress
import json 
import re
from datetime import datetime, timedelta
from models.enums.RuleBasedScores import RuleBasedScores
from models.enums.SystemPrompts import SystemPrompts
from models.enums.ModelParam import ModelParam
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

class RiskController(BaseController):
    def __init__(self):
        super().__init__()
    def rule_based_score(self, assets) -> list:
        results = []
        for asset in assets:
            score = 0
            findings = []

            expires = asset.get("metadata", {}).get("expires")
            if expires:
                expiry_date = datetime.fromisoformat(expires)
                if expiry_date < datetime.utcnow():
                    score += RuleBasedScores.expired.value
                    findings.append("Certificate is expired")
                elif expiry_date < datetime.utcnow() + timedelta(days=30):
                    score += RuleBasedScores.expiring_soon.value
                    findings.append("Certificate expiring within 30 days")

            if asset.get("type") == "service":
                if asset.get("value", "").startswith("22/"):
                    score += RuleBasedScores.ssh_exposed.value
                    findings.append("SSH service exposed")

            results.append({
                "asset_id": asset.get("id"),
                "rule_score": min(score, 60),
                "findings": findings
            })

        return results
    def build_user_prompt(self, asset) -> str:
        asset_text = json.dumps(asset, indent=2)

        prompt = f"""Analyze this asset and score each unstructured field for security risk.

    Asset:
    {asset_text}

    Return ONLY a JSON object with this structure:
    {{
        "metadata_score": <0-20>,
        "tags_score": <0-10>,
        "banner_score": <0-10>,
        "reasoning": "<one sentence per score>"
    }}

    Scoring guide:
    - metadata_score (0-20):
        * DO NOT score the 'expires' field — it is handled separately by rule-based scoring
        * 20 if any security risk indicator found (CVE, credentials, keys, critical misconfiguration, known vulnerability)
        * 15 if multiple outdated versions or sensitive fields found
        * 10 if single outdated version or mildly sensitive info found
        * 5 if minor hints of risk (unknown versions, incomplete info)
        * 0 if clean, empty, or only contains the 'expires' field

    - tags_score (0-10):
        * 10 if any high-risk tag found (internet-facing, critical, prod, public)
        * 7 if any medium-risk tag found (staging, internal, backend)
        * 3 if any low-risk tag found (dev, test, sandbox)
        * 0 if empty or no recognizable tags

    - banner_score (0-10):
        * 10 if banner reveals known vulnerable software, CVE, or end-of-life version
        * 7 if banner reveals outdated but not critically vulnerable software
        * 3 if banner reveals software version without known issues
        * 0 if empty, unknown, or no banner

    Important rules:
        * Never double-count — if a finding is already covered by rule-based scoring (expires, SSH), do not score it again
        * Score only what is explicitly present in the asset data
        * If metadata only contains 'expires' and nothing else, metadata_score must be 0"""
        return prompt


    def ai_score_unstructured(self, assets: list) -> list:
        results = []

        prompt_template = ChatPromptTemplate.from_messages([
            ("system", SystemPrompts.RISK_PROMPT.value),
            ("user", "{input}")
        ])

        chain = prompt_template | self.llm | JsonOutputParser()

        for asset in assets:
            prompt = self.build_user_prompt(asset)

            parsed = chain.invoke({"input": prompt})

            parsed["metadata_score"] = min(parsed.get("metadata_score", 0), 20)
            parsed["tags_score"]     = min(parsed.get("tags_score", 0), 10)
            parsed["banner_score"]   = min(parsed.get("banner_score", 0), 10)
            parsed["asset_id"]       = asset.get("id")

            results.append(parsed)

        return results

    def total_score(self, ai_scores: list, rule_based_scores: list) -> list:
            results = []
            for ai, rule in zip(ai_scores, rule_based_scores):
                total = ai["metadata_score"] + ai["tags_score"] + ai["banner_score"] + rule["rule_score"]

                if total >= 75:
                    risk_state = "critical"
                elif total >= 50:
                    risk_state = "high"
                elif total >= 25:
                    risk_state = "medium"
                else:
                    risk_state = "low"

                total_reasoning = ai.get("reasoning", "") + " | " + "; ".join(rule["findings"])

                results.append({
                    "asset_id":   rule["asset_id"],
                    "total_score": min(total, 100),
                    "risk_state":  risk_state,
                    "reasoning":   total_reasoning,
                })

            return results