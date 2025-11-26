import polars as pl
from azure.cosmos import CosmosClient, PartitionKey
from azure.cosmos.exceptions import CosmosHttpResponseError
from src.config.settings import settings
import uuid

# Cosmos Setup
client = CosmosClient(settings.COSMOS_ENDPOINT, credential=settings.COSMOS_KEY)

database = client.create_database_if_not_exists(settings.COSMOS_DB)

container = database.create_container_if_not_exists(
    id=settings.COSMOS_CONTAINER_RAW,
    partition_key=PartitionKey(path="/id")
)

def ingest_flights_csv(csv_path: str, batch_size: int = 50000):
    print(f"Loading dataset: {csv_path}")

    df = pl.read_csv(csv_path)
    total_rows = df.height
    print(f"Total rows: {total_rows}")

    for i in range(0, total_rows, batch_size):
        batch = df.slice(i, batch_size)
        records = batch.to_dicts()
        print(f"Inserting batch {i} → {i + len(records)}")

        for r in records:
            r["id"] = str(uuid.uuid4())  # Required partition key

            try:
                container.upsert_item(r)
            except CosmosHttpResponseError as e:
                print("Error inserting:", e)

if __name__ == "__main__":
    ingest_flights_csv(
        r"C:\Users\nikamo46\Desktop\BIGDATA\DB\flights.csv"
    )
