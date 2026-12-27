import json
from pathlib import Path
from .database import connect_database,restaurants_collection,dishes_collection
DATA=Path(__file__).resolve().parents[1]/"dataset"
def seed():
 if not connect_database():raise SystemExit("Check MongoDB URI in .env")
 rs=json.loads((DATA/"restaurants.json").read_text(encoding="utf-8"));ds=json.loads((DATA/"dishes.json").read_text(encoding="utf-8"))
 restaurants_collection.delete_many({});dishes_collection.delete_many({});restaurants_collection.insert_many(rs);dishes_collection.insert_many(ds)
 restaurants_collection.create_index("id",unique=True);dishes_collection.create_index("id",unique=True);dishes_collection.create_index("restaurant_id")
 print(f"Seeded {len(rs)} restaurants and {len(ds)} dishes")
if __name__=="__main__":seed()
