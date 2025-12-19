import pandas as pd
import io
import requests
from app.config import SEO_SHEET_URL
from app.llm import chat_completion

class SeoAgent:
    def __init__(self):
        self.df = self.load_data()

    def load_data(self):
        try:
            response = requests.get(SEO_SHEET_URL)
            response.raise_for_status()
            return pd.read_csv(io.StringIO(response.content.decode('utf-8')))
        except Exception as e:
            print(f"Error loading SEO data: {e}")
            return pd.DataFrame()

    def query_dataframe(self, query):
        columns = list(self.df.columns)
        prompt = f"""
        You are a Python Data Analyst. You have a pandas DataFrame `df`.
        Columns: {columns}
        User Query: "{query}"
        Write a Python code snippet to analyze `df` and store the result in a variable named `result`.
        Rules:
        1. Do NOT import pandas. Assume `df` exists.
        2. Return ONLY the python code.
        """
        code = chat_completion(messages=[{"role": "user", "content": prompt}])
        code = code.replace("```python", "").replace("```", "").strip()
        local_vars = {"df": self.df}
        try:
            exec(code, {}, local_vars)
            result = local_vars.get("result", "No result found")
            if hasattr(result, 'to_dict'): return result.to_dict()
            return str(result)
        except Exception as e:
            return f"Error executing query: {e}"

    async def run(self, query):
        raw_result = self.query_dataframe(query)
        answer_prompt = f"Synthesize an answer. Question: {query}. Result: {raw_result}"
        explanation = chat_completion(messages=[{"role": "user", "content": answer_prompt}])
        return {"agent": "seo", "data": raw_result, "answer": explanation}
