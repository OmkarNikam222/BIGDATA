from pymongo import MongoClient
from src.config.settings import settings

client = MongoClient(settings.mongo_uri)
db = client[settings.db_name]

def get_collection(name: str):
    return db[name]
