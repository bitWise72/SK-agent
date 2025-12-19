import time
from openai import OpenAI, APIError
from app.config import LITELLM_API_KEY, LITELLM_BASE_URL, LLM_MODEL

client = OpenAI(
    api_key=LITELLM_API_KEY,
    base_url=LITELLM_BASE_URL
)

def chat_completion(messages, model=LLM_MODEL, response_format=None, retries=5):
    base_delay = 1
    for attempt in range(retries):
        try:
            params = {"model": model, "messages": messages}
            if response_format:
                params["response_format"] = response_format
            response = client.chat.completions.create(**params)
            return response.choices[0].message.content
        except APIError as e:
            if e.status_code == 429:
                wait_time = base_delay * (2 ** attempt)
                print(f"Rate limited. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise e
    raise Exception("Max retries exceeded")
