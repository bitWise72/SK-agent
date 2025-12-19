import json
from app.llm import chat_completion
from app.agents.analytics import AnalyticsAgent
from app.agents.seo import SeoAgent

class Orchestrator:
    def __init__(self):
        self.analytics_agent = AnalyticsAgent()
        self.seo_agent = SeoAgent()

    async def route_and_execute(self, query, property_id=None):
        prompt = f"""
        Classify the query into: "ANALYTICS" (traffic, users), "SEO" (audit, tags, technical), or "BOTH".
        Query: "{query}"
        Return JSON: {{"intent": "..."}}
        """
        response = chat_completion(messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"})
        intent = json.loads(response).get("intent", "ANALYTICS")
        
        if intent == "ANALYTICS":
            if not property_id: return {"error": "Property ID missing for Analytics"}
            return await self.analytics_agent.run(query, property_id)
        elif intent == "SEO":
            return await self.seo_agent.run(query)
        elif intent == "BOTH":
            analytics_data = await self.analytics_agent.run(query, property_id)
            seo_data = await self.seo_agent.run(query)
            fusion_prompt = f"Combine insights. Query: {query}. Analytics: {analytics_data['answer']}. SEO: {seo_data['answer']}"
            unified = chat_completion(messages=[{"role": "user", "content": fusion_prompt}])
            return {"answer": unified, "sources": {"analytics": analytics_data, "seo": seo_data}}
