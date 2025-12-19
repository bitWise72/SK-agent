import pandas as pd
import io
import requests
import numpy as np
from app.config import SEO_SHEET_URL
from app.llm import chat_completion

class SeoAgent:
    def __init__(self):
        self.df = self.load_data()

    def load_data(self):
        try:
            print(f"Fetching data from: {SEO_SHEET_URL}")
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
            response = requests.get(SEO_SHEET_URL, headers=headers)
            response.raise_for_status()
            
            if "<!DOCTYPE html>" in response.text[:100]:
                print("ERROR: Google returned a webpage, not a CSV.")
                return pd.DataFrame()

            df = pd.read_csv(io.StringIO(response.content.decode('utf-8')))
            df.columns = [c.strip() for c in df.columns]
            print(f"SUCCESS: Loaded {len(df)} rows. Columns: {list(df.columns)[:5]}...") 
            return df
        except Exception as e:
            print(f"Error loading SEO data: {e}")
            return pd.DataFrame()

    def query_dataframe(self, query):
        columns = list(self.df.columns)
        if not columns:
            return "Data not loaded. Please check logs."

        prompt = f"""
        You are a Python Data Analyst. You have a pandas DataFrame `df`.
        Columns: {columns}
        User Query: "{query}"
        
        Write a Python code snippet to analyze `df` and store the result in a variable named `result`.
        
        Rules:
        1. Use EXACT column names.
        2. Handle missing values (NaN) by filling them or ignoring them.
        3. Return ONLY the python code.
        """
        code = chat_completion(messages=[{"role": "user", "content": prompt}])
        code = code.replace("```python", "").replace("```", "").strip()
        
        local_vars = {"df": self.df}
        try:
            exec(code, {}, local_vars)
            result = local_vars.get("result", "No result found")
          
            if hasattr(result, 'replace'):
                result = result.replace([np.inf, -np.inf], None)
                result = result.fillna("") 
            
            if hasattr(result, 'to_dict'): 
                if isinstance(result, pd.DataFrame):
                    return result.to_dict(orient='records')
                return result.to_dict()
            if hasattr(result, 'tolist'): 
                return result.tolist()
            return str(result)
            
        except Exception as e:
            return f"Error executing query: {e}"

    async def run(self, query):
        raw_result = self.query_dataframe(query)
        answer_prompt = f"Synthesize an answer. Question: {query}. Result: {raw_result}"
        explanation = chat_completion(messages=[{"role": "user", "content": answer_prompt}])
        return {"agent": "seo", "data": raw_result, "answer": explanation}