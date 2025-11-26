import streamlit as st
from azure.cosmos import CosmosClient
from src.config.settings import settings
import pandas as pd

client = CosmosClient(settings.COSMOS_ENDPOINT, credential=settings.COSMOS_KEY)
db = client.get_database_client(settings.COSMOS_DB)
agg = db.get_container_client(settings.COSMOS_CONTAINER_AGG)

st.title("US Flights Dashboard - CosmosDB Aggregations")

items = list(agg.read_all_items())

df = pd.DataFrame(items)

st.subheader("Average Arrival Delay per Airline")
st.bar_chart(df.set_index("AIRLINE")["avg_arr_delay"])
