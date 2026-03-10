import os 
import yaml
from dotenv import load_dotenv

load_dotenv()

with open(r'D:\SQL_Agent\config\config.yml','r') as f:
    config = yaml.safe_load(f)


DB_HOST = os.getenv("DB_HOST")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DATABASE_CONFIG = config["database"]
MODEL_CONFIG = config["models"]

print(MODEL_CONFIG)