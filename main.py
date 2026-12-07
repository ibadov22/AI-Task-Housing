from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from train import FEATURES


@asynccontextmanager
async def lifespan(app: FastAPI):
    path = Path(__file__).with_name("model.pkl")
    app.state.artifact = joblib.load(path)
    yield


app = FastAPI(title="Mənzil qiyməti ML API", lifespan=lifespan)


class Apartment(BaseModel):
    city: str = Field(min_length=1)
    sqm: float = Field(gt=0, allow_inf_nan=False)
    bedrooms: int = Field(ge=0)
    bathrooms: int = Field(ge=1)


class Prediction(BaseModel):
    priceAzn: float


@app.get("/cities", response_model=list[str])
def cities(request: Request):
    return request.app.state.artifact["cities"]


@app.post("/predict", response_model=Prediction)
def predict(apartment: Apartment, request: Request):
    artifact = request.app.state.artifact
    city_lookup = {city.casefold(): city for city in artifact["cities"]}
    city = city_lookup.get(apartment.city.strip().casefold())
    if city is None:
        raise HTTPException(status_code=422, detail="Bu şəhər modeldə mövcud deyil.")

    row = pd.DataFrame(
        [[city, apartment.sqm, apartment.bedrooms, apartment.bathrooms]],
        columns=FEATURES,
    )
    amount = float(artifact["model"].predict(row)[0])
    return Prediction(priceAzn=round(max(0, amount), 2))
