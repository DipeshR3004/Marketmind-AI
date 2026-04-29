import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

async def clear_cache():
    load_dotenv()
    url = "mongodb://Vayu_db_user:YLmvUmiF8GwOBvOC@ac-udkvgya-shard-00-00.lzp6lfh.mongodb.net:27017,ac-udkvgya-shard-00-01.lzp6lfh.mongodb.net:27017,ac-udkvgya-shard-00-02.lzp6lfh.mongodb.net:27017/marketmind?ssl=true&replicaSet=atlas-udkvgya-shard-0&authSource=admin&retryWrites=true&w=majority&tlsAllowInvalidCertificates=true&tlsAllowInvalidHostnames=true"
    client = AsyncIOMotorClient(url)
    db = client.get_default_database()
    print("Clearing predictions_cache...")
    res = await db["predictions_cache"].delete_many({})
    print(f"Deleted {res.deleted_count} cached entries.")
    client.close()

if __name__ == "__main__":
    asyncio.run(clear_cache())
