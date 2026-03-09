# Sanskrit Shloka Dataset API

This is a FastAPI app built on top of the uploaded `sanskrit_10000_shloka_fixed_10000.csv` dataset.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

## Endpoints

- `GET /` - health and endpoint summary
- `GET /verses?limit=20&offset=0`
- `GET /verses/{id}`
- `GET /verses?scripture=Bhagavad Gita`
- `GET /verses?theme=Dharma`
- `GET /search?q=Krishna`
- `GET /themes`
- `GET /scriptures`

## Deploy

### Render
- Create a new Web Service
- Upload this folder or connect a repo
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`

### Railway
- New Project -> Deploy from GitHub or ZIP
- Start command: `uvicorn app:app --host 0.0.0.0 --port $PORT`
