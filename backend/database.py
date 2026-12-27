import os
from dotenv import load_dotenv
from pymongo import MongoClient
load_dotenv()
MONGO_URI=os.getenv("MONGO_URI","")
DATABASE_NAME=os.getenv("DATABASE_NAME","twiggy_genie")
client=MongoClient(MONGO_URI,serverSelectionTimeoutMS=8000) if MONGO_URI else None
db=client[DATABASE_NAME] if client else None
restaurants_collection=db["restaurants"] if db is not None else None
dishes_collection=db["dishes"] if db is not None else None
users_collection=db["users"] if db is not None else None
carts_collection=db["carts"] if db is not None else None
orders_collection=db["orders"] if db is not None else None
previews_collection=db["order_previews"] if db is not None else None
def connect_database():
 if not client: print("MONGO_URI missing; configure .env"); return False
 try: client.admin.command("ping"); print("MongoDB Connected Successfully! Database:",DATABASE_NAME); return True
 except Exception as e: print("MongoDB Connection Failed:",e); return False
def ensure_db(c):
 if c is None: raise RuntimeError("MongoDB is not configured. Set MONGO_URI in .env")
