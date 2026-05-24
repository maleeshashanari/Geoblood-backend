import os
# TODO 1: Import 'MongoClient' and 'ConnectionFailure' from the pymongo library.
# 🔍 Hint: Google -> "how to import MongoClient pymongo"
from pymongo import MongoClient, connectionFailure 

# TODO 2: Import 'load_dotenv' to read our secret variables from the .env file.
from dotenv import load_dotenv

# TODO 3: Call the function to load the environment variables.
load_dotenv()

# TODO 4: Use the 'os' module to fetch the "MONGODB_URL" from the environment.
# 🔍 Hint: Google -> "python os.getenv"
MONGODB_URL = os.getenv("MONGODB_URL")

# Connect to MongoDB
try:
    # TODO 5: Initialize the MongoClient using the URL we just fetched.
    client = MongoClient(mongodb_url)

    # TODO 6: Select our specific database named "geoblood_db".
    # 🔍 Hint: Google -> "pymongo select database"
    db = client.geoblood_db

    # TODO 7: Send a 'ping' command to the admin database to verify the connection is actually working.
    # 🔍 Hint: Google -> "pymongo ping database"
    client.admin.command('ping')
    
    print("✅ Great! Successfully connected to the MongoDB Atlas database.")

except ConnectionFailure:
    print("❌ Oh no! Can't connect to the database. Please check whether the URL is correct.")
except Exception as e:
    print(f"❌ Something went wrong: {e}")