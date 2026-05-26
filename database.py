import os
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from dotenv import load_dotenv

# .env file එකේ තියෙන දත්ත කියවීම
load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL")

# MongoDB එකට Connect වීම
try:
    client = MongoClient(MONGODB_URL)

    # "geoblood_db" කියන අපේ ප්‍රධාන database එක තෝරාගැනීම
    db = client.geoblood_db

    # Connection එක හරිද කියලා check කරන්න Ping එකක් යවනවා
    client.admin.command('ping')
    print("✅ Great! Successfully connected to the MongoDB Atlas database.")

except ConnectionFailure:
    print("❌ Oh no! Can't connect to the database. Please check whether the URL is correct.")
except Exception as e:
    print(f"❌ Something went wrong: {e}")