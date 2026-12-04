import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

uri = os.getenv("MONGODB_URI")
db_name = os.getenv("MONGODB_DB")
client = MongoClient(uri, serverSelectionTimeoutMS=5000, tz_aware=True)
market = client[db_name]

if __name__ == "__main__":
    client.admin.command("ping")
    print(market.list_collection_names())
    print(f"Connected to {db_name}")
