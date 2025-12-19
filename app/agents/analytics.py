import os
import json
from datetime import datetime
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import RunReportRequest, DateRange, Metric, Dimension
from app.llm import chat_completion
from app.config import CREDENTIALS_PATH

class AnalyticsAgent:
    def __init__(self):
        if os.path.exists(CREDENTIALS_PATH):
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = CREDENTIALS_PATH
            self.client = BetaAnalyticsDataClient()
        else:
            print("Warning: credentials.json not found.")
            self.client = None

    def infer_report_plan(self, query):
        prompt = f"""
        You are a Google Analytics 4 (GA4) expert. 
        Convert the user query into a structured JSON for the GA4 Data API.
        Current Date: {datetime.now().strftime("%Y-%m-%d")}
        Rules:
        1. 'date_ranges': List of objects with 'start_date' and 'end_date' (YYYY-MM-DD or '30daysAgo', 'yesterday', 'today').
        2. 'metrics': List of valid GA4 metric names (e.g., 'activeUsers', 'sessions', 'screenPageViews').
        3. 'dimensions': List of valid GA4 dimension names (e.g., 'pagePath', 'city', 'date').
        Query: "{query}"
        Return ONLY valid JSON.
        """
        response = chat_completion(messages=[{"role": "user", "content": prompt}], response_format={"type": "json_object"})
        return json.loads(response)

    def fetch_data(self, property_id, plan):
        if not self.client:
            return [{"error": "GA4 Client not initialized - Missing credentials.json"}]
        request = RunReportRequest(
            property=f"properties/{property_id}",
            dimensions=[Dimension(name=d) for d in plan.get('dimensions', [])],
            metrics=[Metric(name=m) for m in plan.get('metrics', [])],
            date_ranges=[DateRange(start_date=d['start_date'], end_date=d['end_date']) for d in plan.get('date_ranges', [])]
        )
        try:
            response = self.client.run_report(request)
            data = []
            for row in response.rows:
                item = {}
                for i, dim in enumerate(row.dimension_values):
                    item[plan['dimensions'][i]] = dim.value
                for i, met in enumerate(row.metric_values):
                    item[plan['metrics'][i]] = met.value
                data.append(item)
            return data
        except Exception as e:
            return [{"error": str(e)}]

    async def run(self, query, property_id):
        plan = self.infer_report_plan(query)
        raw_data = self.fetch_data(property_id, plan)
        summary_prompt = f"Analyze this GA4 data. Question: {query}. Data: {json.dumps(raw_data, indent=2)}"
        explanation = chat_completion(messages=[{"role": "user", "content": summary_prompt}])
        return {"agent": "analytics", "data": raw_data, "answer": explanation}
