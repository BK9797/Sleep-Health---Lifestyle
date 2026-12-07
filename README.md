# Sleep Health & Lifestyle

A React interface and FastAPI API for the two saved XGBoost pipelines. Upload a CSV with one profile or choose a sample to get a sleep-disorder flag and a daytime fatigue score. The models were trained on synthetic data for an educational project.

## Run locally

Use Python 3.12 and Node.js 24. On macOS, install OpenMP first if it is missing (`brew install libomp`).

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
.venv/bin/python -m uvicorn backend.main:app
```

Open [the app](http://127.0.0.1:8000). FastAPI serves the built React app and exposes [interactive API docs](http://127.0.0.1:8000/docs). For frontend development, keep FastAPI running and use `npm --prefix frontend run dev` to start Vite with its API proxy.

## Run with Docker

```sh
docker build -t sleep-health .
docker run --rm -p 127.0.0.1:8000:8000 sleep-health
```

The container listens on port 8000. Use `GET /api/health` for a readiness check.

## Test CSVs

Each file contains a header and one synthetic profile drawn from the notebook's holdout data. You can use either file with both models.

| CSV | Expected classification | Expected fatigue score |
| --- | --- | ---: |
| [Class 0](samples/class-0-no-flag.csv) | No flag | 23.52 |
| [Class 1](samples/class-1-flagged.csv) | Flagged | 69.64 |

For your own file, use the 17 column names in the samples. Use UTF-8, a header, and one data row. Column order can vary. Enter `shift_work` and `smoker` as 0 or 1. The API ignores extra columns such as `person_id` and the target labels.

```sh
curl -F "file=@samples/class-1-flagged.csv" http://127.0.0.1:8000/api/predict
```
