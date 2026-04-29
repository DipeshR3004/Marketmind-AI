import asyncio
import ssl
import certifi
from motor.motor_asyncio import AsyncIOMotorClient
import sys

URL = "mongodb+srv://Vayu_db_user:YLmvUmiF8GwOBvOC@cluster0.lzp6lfh.mongodb.net/?appName=Cluster0"

async def test_conn(name, **kwargs):
    print(f"\n--- Testing: {name} ---")
    try:
        client = AsyncIOMotorClient(URL, serverSelectionTimeoutMS=3000, **kwargs)
        # Try a simple command
        await client.admin.command('ping')
        print(f"SUCCESS: {name}")
        return True
    except Exception as e:
        print(f"FAILED: {name} | Error: {type(e).__name__}: {e}")
        return False

async def main():
    print(f"Python version: {sys.version}")
    
    # Mode 1: Default
    await test_conn("Default")
    
    # Mode 2: Certifi
    await test_conn("Certifi", tlsCAFile=certifi.where())
    
    # Mode 3: Insecure URI
    insecure_url = URL + ("&" if "?" in URL else "?") + "tlsAllowInvalidCertificates=true"
    try:
        client = AsyncIOMotorClient(insecure_url, serverSelectionTimeoutMS=3000)
        await client.admin.command('ping')
        print("SUCCESS: Insecure URI")
    except Exception as e:
        print(f"FAILED: Insecure URI | Error: {e}")

    # Mode 4: Aggressive SSL Context
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    await test_conn("Aggressive SSL Context", ssl_context=ctx)

if __name__ == "__main__":
    asyncio.run(main())
