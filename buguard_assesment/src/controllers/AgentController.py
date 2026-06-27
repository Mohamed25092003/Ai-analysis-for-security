from controllers.BaseController import BaseController
from langchain.agents import create_agent
from tools.AgentTool import query_assets, risk_assessment, enrich_assets, generate_report


class AgentController(BaseController):
    def __init__(self):
        super().__init__()

        self.tools = [query_assets, risk_assessment, enrich_assets, generate_report]

        self.agent = create_agent(
            model=self.llm,
            tools=self.tools,
            system_prompt="""You are a cybersecurity agent for DarkAtlas platform.

        Available tools (use ONLY these exact names):
        - query_assets: search or find or show assets
        - risk_assessment: score risk
        - enrich_assets: enrich metadata
        - generate_report: generate report

        STRICT RULES:
        - Keep query_assets arguments SHORT — max 3 words e.g. "expired certificates"
        - NEVER build complex query strings with AND, OR, colons, or filters
        - NEVER retry or call the same tool twice
        - NEVER call a tool that was not requested by the user
        - Only use data returned by tools — never invent findings
        - Call tools in order of what the user asked for then STOP"""
        )

    def run(self, query: str, assets: list = None) -> dict:
        if assets:
            full_input = f"{query}\n\nAssets to use:\n{assets}"
        else:
            full_input = query

        inputs = {"messages": [{"role": "user", "content": full_input}]}
        result = self.agent.invoke(inputs)

        tool_results = {}
        final_message = ""

        for msg in result["messages"]:
            # Collect tool results
            if hasattr(msg, "name") and msg.name and hasattr(msg, "content"):
                import json
                try:
                    tool_results[msg.name] = json.loads(msg.content)
                except:
                    tool_results[msg.name] = msg.content

            # Collect final AI message
            if hasattr(msg, "content") and msg.content:
                if not hasattr(msg, "tool_calls") or not msg.tool_calls:
                    if not hasattr(msg, "name") or not msg.name:
                        final_message = msg.content

        return {
            "summary": final_message,
            "tool_results": tool_results
        }