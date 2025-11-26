from azure.cosmos import CosmosClient
from src.config.settings import settings

client = CosmosClient(settings.COSMOS_ENDPOINT, credential=settings.COSMOS_KEY)
db = client.get_database_client(settings.COSMOS_DB)
raw = db.get_container_client(settings.COSMOS_CONTAINER_RAW)
agg = db.create_container_if_not_exists(id=settings.COSMOS_CONTAINER_AGG, partition_key="/id")

def aggregate_delays():
    query = """
    SELECT c.AIRLINE, AVG(c.ARRIVAL_DELAY) AS avg_arr_delay
    FROM c
    WHERE c.ARRIVAL_DELAY > 0
    GROUP BY c.AIRLINE
    """

    results = list(raw.query_items(query=query, enable_cross_partition_query=True))

    for r in results:
        r["id"] = r["AIRLINE"]
        agg.upsert_item(r)

    print("Aggregated results inserted!")
