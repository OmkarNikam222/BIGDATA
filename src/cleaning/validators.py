from pydantic import BaseModel
from typing import Optional

class FlightRecord(BaseModel):
    id: str
    AIRLINE: str
    ORIGIN_AIRPORT: str
    DESTINATION_AIRPORT: str
    DISTANCE: Optional[int]
    DEPARTURE_DELAY: Optional[float]
    ARRIVAL_DELAY: Optional[float]
