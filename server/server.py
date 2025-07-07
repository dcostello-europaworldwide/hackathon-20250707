# Load delay probability data from CSV
DELAY_PROB_CSV_PATH = os.path.join(os.path.dirname(__file__), 'delay-probability.csv')
if os.path.exists(DELAY_PROB_CSV_PATH):
    delay_prob_df = pd.read_csv(DELAY_PROB_CSV_PATH)
else:
    delay_prob_df = pd.DataFrame()

from fastapi import FastAPI, Query
from pydantic import BaseModel
from typing import List
import pandas as pd
import os

app = FastAPI()

# Load airport data from CSV
AIRPORT_CSV_PATH = os.path.join(os.path.dirname(__file__), '../airport_ids.csv')
if os.path.exists(AIRPORT_CSV_PATH):
    airport_df = pd.read_csv(AIRPORT_CSV_PATH)
    airport_dict = dict(zip(airport_df['AirportID'].astype(str), airport_df['AirportName']))
else:
    airport_df = pd.DataFrame(columns=["AirportID", "AirportName"])
    airport_dict = {}

class AirportInfo(BaseModel):
    airport_id: str
    airport_name: str

class AirportListResponse(BaseModel):
    airports: List[AirportInfo]

@app.get("/airports", response_model=AirportListResponse)
def get_airports():
    airports = [AirportInfo(airport_id=str(row['AirportID']), airport_name=row['AirportName']) for _, row in airport_df.iterrows()]
    return AirportListResponse(airports=airports)

# Example endpoint using airport_ids.csv data
# Example endpoint using airport_ids.csv data
@app.get("/airport_name")
def get_airport_name(airport_id: str = Query(..., description="Airport identifier")):
    name = airport_dict.get(str(airport_id))
    if name:
        return {"airport_id": airport_id, "airport_name": name}
    else:
        return {"airport_id": airport_id, "airport_name": None, "error": "Airport not found"}

# Endpoint to query delay-probability.csv by DayofMonth and DestAirportID
@app.get("/delay_probability")
def get_delay_probability(
    day_of_month: int = Query(..., ge=1, le=31, description="Day of the month (1-31)"),
    dest_airport_id: str = Query(..., description="Destination Airport ID")
):
    if delay_prob_df.empty:
        return {"error": "Delay probability data not available."}
    filtered = delay_prob_df[(delay_prob_df['DayofMonth'] == day_of_month) & (delay_prob_df['DestAirportID'].astype(str) == str(dest_airport_id))]
    if filtered.empty:
        return {"DayofMonth": day_of_month, "DestAirportID": dest_airport_id, "ProbDelayedOver15": None, "error": "No data found for given parameters."}
    # If multiple rows, return all as a list
    results = filtered.to_dict(orient='records')
    return {"results": results}