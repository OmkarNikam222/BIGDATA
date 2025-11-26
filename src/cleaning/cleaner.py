import polars as pl
from azure.cosmos import CosmosClient, PartitionKey
from src.config.settings import settings

def clean_flights(df: pl.DataFrame) -> pl.DataFrame:
    # Basic cleaning operations
    df = df.with_columns([
        pl.col("ARR_DELAY").fill_null(0),
        pl.col("DEP_DELAY").fill_null(0),
        pl.col("AIR_TIME").fill_null(0),
        pl.col("DISTANCE").fill_null(0),
        pl.col("CANCELLED").fill_null(0).cast(pl.Int8),
        pl.col("DIVERTED").fill_null(0).cast(pl.Int8),
    ])

    # Remove negative distance or flight time
    df = df.filter(pl.col("DISTANCE") > 0)

    # Any more rules you want…
    return df

def run_cleaning():
    client = CosmosClient(settings.COSMOS_ENDPOINT, credential=settings.COSMOS_KEY)
    db = client.get_database_client(settings.COSMOS_DB)

    # Create cleaned container if not exists
    cleaned_container = db.create_container_if_not_exists(
        id=settings.COSMOS_CONTAINER_CLEAN,
        partition_key=PartitionKey(path="/id")
    )

    # Read raw data
    raw_container = db.get_container_client(settings.COSMOS_CONTAINER_RAW)

    print("Reading raw data...")
    items = list(raw_container.read_all_items())
    df = pl.DataFrame(items)

    print("Cleaning...")
    df_clean = clean_flights(df)

    print("Writing cleaned data...")
    for row in df_clean.to_dicts():
        cleaned_container.upsert_item(row)

    print("Cleaning completed.")

if __name__ == "__main__":
    run_cleaning()
