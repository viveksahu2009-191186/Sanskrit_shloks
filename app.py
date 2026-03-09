from __future__ import annotations

from functools import lru_cache
from typing import Optional

import pandas as pd
from fastapi import FastAPI, HTTPException, Query

DATA_PATH = "./sanskrit_10000_shloka_fixed_10000.csv"

app = FastAPI(
    title="Sanskrit Shloka Dataset API",
    description="API for browsing and searching a 10,000-row Sanskrit shloka dataset.",
    version="1.0.0",
)


@lru_cache(maxsize=1)
def load_df() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH).fillna("")
    return df


def normalize_record(row: pd.Series) -> dict:
    return {
        "id": int(row["ID"]),
        "scripture_source": row["Scripture Source"],
        "chapter_or_canto": row["Chapter / Canto"],
        "verse_number": str(row["Verse Number"]),
        "sanskrit_shloka_devanagari": row["Sanskrit Shloka (Devanagari)"],
        "transliteration_iast": row["Transliteration (IAST)"],
        "english_meaning": row["English Meaning"],
        "main_theme": row["Main Theme"],
        "keywords": row["Keywords"],
        "meter": row["Meter"],
        "rishi_or_speaker": row["Rishi / Speaker"],
        "devata": row["Devata"],
        "context_description": row["Context Description"],
        "moral_or_teaching": row["Moral / Teaching"],
        "word_by_word_meaning": row["Word-by-word Meaning"],
        "dataset_tags": row["Dataset Tags"],
    }


@app.get("/")
def home() -> dict:
    df = load_df()
    return {
        "message": "Sanskrit Shloka API is running",
        "total_records": int(len(df)),
        "docs": "/docs",
        "endpoints": [
            "/verses",
            "/verses/{id}",
            "/search?q=krishna",
            "/themes",
            "/scriptures",
        ],
    }


@app.get("/verses")
def list_verses(
    limit: int = Query(default=20, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    scripture: Optional[str] = None,
    theme: Optional[str] = None,
):
    df = load_df()
    filtered = df

    if scripture:
        filtered = filtered[
            filtered["Scripture Source"].str.contains(scripture, case=False, na=False)
        ]
    if theme:
        filtered = filtered[
            filtered["Main Theme"].str.contains(theme, case=False, na=False)
        ]

    total = int(len(filtered))
    rows = filtered.iloc[offset : offset + limit]
    return {
        "total": total,
        "count": int(len(rows)),
        "limit": limit,
        "offset": offset,
        "items": [normalize_record(r) for _, r in rows.iterrows()],
    }


@app.get("/verses/{verse_id}")
def get_verse(verse_id: int):
    df = load_df()
    matched = df[df["ID"] == verse_id]
    if matched.empty:
        raise HTTPException(status_code=404, detail="Verse not found")
    return normalize_record(matched.iloc[0])


@app.get("/search")
def search_verses(
    q: str = Query(..., min_length=1, description="Search text across multiple fields"),
    limit: int = Query(default=20, ge=1, le=100),
):
    df = load_df()
    text_columns = [
        "Scripture Source",
        "Chapter / Canto",
        "Verse Number",
        "Sanskrit Shloka (Devanagari)",
        "Transliteration (IAST)",
        "English Meaning",
        "Main Theme",
        "Keywords",
        "Meter",
        "Rishi / Speaker",
        "Devata",
        "Context Description",
        "Moral / Teaching",
        "Word-by-word Meaning",
        "Dataset Tags",
    ]
    mask = pd.Series(False, index=df.index)
    for col in text_columns:
        mask = mask | df[col].astype(str).str.contains(q, case=False, na=False)
    results = df[mask].head(limit)
    return {
        "query": q,
        "count": int(len(results)),
        "items": [normalize_record(r) for _, r in results.iterrows()],
    }


@app.get("/themes")
def themes():
    df = load_df()
    values = sorted({str(v).strip() for v in df["Main Theme"].tolist() if str(v).strip()})
    return {"count": len(values), "items": values}


@app.get("/scriptures")
def scriptures():
    df = load_df()
    values = sorted({str(v).strip() for v in df["Scripture Source"].tolist() if str(v).strip()})
    return {"count": len(values), "items": values}
