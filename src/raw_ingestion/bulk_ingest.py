import asyncio
import polars as pl
import uuid
import ujson
from azure.cosmos.aio import CosmosClient
from azure.cosmos import PartitionKey
from src.config.settings import settings

BATCH_SIZE = 5000
CONCURRENCY = 20  # 20 parallel workers


async def create_container(db):
    try:
        container = db.get_container_client(settings.COSMOS_CONTAINER_RAW)
        await container.read()
    except Exception:
        print("Container not found. Creating...")
        container = await db.create_container(
            id=settings.COSMOS_CONTAINER_RAW,
            partition_key=PartitionKey(path="/id")
        )
    return container


async def bulk_insert(container, records):
    tasks = []
    for record in records:
        record["id"] = str(uuid.uuid4())
        tasks.append(container.upsert_item(record))

    await asyncio.gather(*tasks)


async def ingest_bulk(csv_path: str):
    print(f"Loading dataset: {csv_path}")
    df = pl.read_csv(csv_path)
    total_rows = df.height
    print(f"Total rows: {total_rows}")

    print("Connecting to Cosmos DB...")
    client = CosmosClient(settings.COSMOS_ENDPOINT, credential=settings.COSMOS_KEY)
    db = client.get_database_client(settings.COSMOS_DB)
    container = await create_container(db)

    for i in range(0, total_rows, BATCH_SIZE):
        batch = df.slice(i, BATCH_SIZE).to_dicts()
        print(f"Submitting batch {i} → {i + len(batch)}")

        # Process in parallel
        chunks = [batch[x:x+CONCURRENCY] for x in range(0, len(batch), CONCURRENCY)]

        for chunk in chunks:
            await bulk_insert(container, chunk)

    print("Bulk ingestion completed.")

    await client.close()


if __name__ == "__main__":
    asyncio.run(
        ingest_bulk(
            r"C:\Users\nikamo46\Desktop\BIGDATA\DB\flights.csv"
        )
    )
