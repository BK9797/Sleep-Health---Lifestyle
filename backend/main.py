import csv
import io
from contextlib import asynccontextmanager
from math import isfinite
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
MAX_CSV_BYTES = 64 * 1024
CATEGORICAL = {"gender", "occupation"}
BINARY = {"shift_work", "smoker"}
SAMPLES = {
    0: "class-0-no-flag.csv",
    1: "class-1-flagged.csv",
}


class Prediction(BaseModel):
    sleep_disorder_class: Literal[0, 1]
    sleep_disorder_label: str
    flagged_probability: float
    daytime_fatigue_score: float


@asynccontextmanager
async def lifespan(app: FastAPI):
    classifier = joblib.load(ROOT / "models" / "classification_xgboost.joblib")
    regressor = joblib.load(ROOT / "models" / "regression_xgboost.joblib")
    features = tuple(classifier.feature_names_in_)
    if set(features) != set(regressor.feature_names_in_) or list(classifier.classes_) != [0, 1]:
        raise RuntimeError("The models must share the same inputs and predict classes 0 and 1.")
    app.state.classifier = classifier
    app.state.regressor = regressor
    app.state.features = features
    yield


app = FastAPI(title="Sleep Health & Lifestyle", lifespan=lifespan)


def read_profile(content: bytes, features: tuple[str, ...]) -> pd.DataFrame:
    try:
        source = io.StringIO(content.decode("utf-8-sig"), newline="")
        reader = csv.reader(source, strict=True)
        headers = [column.strip().lower() for column in next(reader, [])]
        rows = [row for row in reader if row]
    except (UnicodeDecodeError, csv.Error) as error:
        raise ValueError("Upload a valid UTF-8 CSV file.") from error

    if not headers or "" in headers:
        raise ValueError("The CSV needs a header with a name for each column.")
    if len(set(headers)) != len(headers):
        raise ValueError("CSV column names must be unique.")
    if len(rows) != 1 or len(rows[0]) != len(headers):
        raise ValueError("The CSV must contain exactly one data row with a field for each column.")

    row = dict(zip(headers, rows[0]))
    missing = [feature for feature in features if feature not in row]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}.")

    profile = {}
    for feature in features:
        value = row[feature].strip()
        if not value:
            raise ValueError(f"Enter a value for {feature}.")
        if feature in CATEGORICAL:
            profile[feature] = value
            continue

        try:
            number = float(value)
        except ValueError as error:
            raise ValueError(f"{feature} must be a number.") from error
        if not isfinite(number):
            raise ValueError(f"{feature} must be a finite number.")
        if feature in BINARY and number not in (0, 1):
            raise ValueError(f"{feature} must be 0 or 1.")
        profile[feature] = number

    return pd.DataFrame([profile], columns=features)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/samples/{class_id}")
def sample(class_id: int):
    if class_id not in SAMPLES:
        raise HTTPException(status_code=404, detail="Sample class must be 0 or 1.")
    filename = SAMPLES[class_id]
    return FileResponse(ROOT / "samples" / filename, media_type="text/csv", filename=filename)


@app.post("/api/predict")
def predict(request: Request, file: UploadFile) -> Prediction:
    if file.size is not None and file.size > MAX_CSV_BYTES:
        raise HTTPException(status_code=413, detail="The CSV must be at most 64 KB.")
    content = file.file.read(MAX_CSV_BYTES + 1)
    if len(content) > MAX_CSV_BYTES:
        raise HTTPException(status_code=413, detail="The CSV must be at most 64 KB.")
    state = request.app.state
    try:
        profile = read_profile(content, state.features)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    class_id = int(state.classifier.predict(profile)[0])
    flagged_probability = float(state.classifier.predict_proba(profile)[0, 1])
    fatigue_score = float(state.regressor.predict(profile.loc[:, state.regressor.feature_names_in_])[0])
    return Prediction(
        sleep_disorder_class=class_id,
        sleep_disorder_label="Flagged" if class_id == 1 else "No flag",
        flagged_probability=flagged_probability,
        daytime_fatigue_score=fatigue_score,
    )


frontend = ROOT / "frontend" / "dist"
if (frontend / "index.html").is_file():
    app.mount("/", StaticFiles(directory=frontend, html=True), name="frontend")
