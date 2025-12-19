import os
from dotenv import load_dotenv

load_dotenv()

LITELLM_API_KEY = os.getenv("LITELLM_API_KEY") 


LITELLM_BASE_URL = "http://3.110.18.218"

LLM_MODEL = "gemini-2.5-flash"

SEO_SHEET_URL = "https://docs.google.com/spreadsheets/d/1zzf4ax_H2WiTBVrJigGjF2Q3Yz-qy2qMCbAMKVI6VEE/export?format=csv&gid=1438203274"

CREDENTIALS_PATH = os.path.join(os.getcwd(), "credentials.json")
