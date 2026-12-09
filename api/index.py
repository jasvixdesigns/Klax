"""KLAX catalogue and enquiry API. Run locally with uvicorn api.index:app."""
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
from uuid import uuid4
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

class Subscription(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    email: str = Field(min_length=3, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return value.lower()

class Enquiry(Subscription):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(min_length=7, max_length=24, pattern=r"^[0-9+(). -]+$")
    state: str = Field(min_length=1, max_length=100)
    city: str = Field(min_length=1, max_length=100)
    collection: Literal["Tesela", "Selaasa", "Both collections"]
    sheet_code: str = Field(default="", max_length=40)
    message: str = Field(default="", max_length=600)

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value):
        if not 7 <= len(re.sub(r"\D", "", value)) <= 15:
            raise ValueError("Enter 7 to 15 digits.")
        return value

@app.get("/api/sheets")
def sheets(collection: str = Query(default="", max_length=40)):
    with closing(sqlite3.connect(f"file:{ROOT}/database/catalog.sqlite?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute(
            "SELECT * FROM sheets WHERE ? IN ('','Both collections') OR collection=? ORDER BY collection,code",
            (collection, collection))
        return [dict(row) for row in rows]

def save(kind, record):
    if os.getenv("VERCEL") or os.getenv("BLOB_READ_WRITE_TOKEN"):
        from vercel.blob import BlobClient
        key = record.get("reference") or sha256(record["email"].encode()).hexdigest()
        with BlobClient() as client:
            client.put(f"{kind}/{key}.json", json.dumps(record).encode(), access="private",
                       content_type="application/json", overwrite=kind == "subscriptions")
        return
    path = Path(os.getenv("KLAX_DATABASE", ROOT / "var" / "enquiries.sqlite"))
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript((ROOT / "database/schema.sql").read_text())
        if kind == "subscriptions":
            db.execute("INSERT INTO subscriptions(email,created_at) VALUES(:email,:created_at) ON CONFLICT(email) DO NOTHING", record)
        else:
            db.execute("""INSERT INTO enquiries
                (reference,created_at,name,email,phone,state,city,collection,sheet_code,message)
                VALUES (:reference,:created_at,:name,:email,:phone,:state,:city,:collection,:sheet_code,:message)""", record)

@app.post("/api/enquiries", status_code=201)
def create_enquiry(enquiry: Enquiry):
    if enquiry.sheet_code and enquiry.sheet_code not in {row["code"] for row in sheets(enquiry.collection)}:
        raise HTTPException(422, "Choose a sheet from the selected collection.")
    reference = "KLX-" + uuid4().hex[:16].upper()
    save("enquiries", dict(enquiry.model_dump(), reference=reference, created_at=datetime.now(timezone.utc).isoformat()))
    return {"reference": reference}

@app.post("/api/subscriptions")
def subscribe(subscription: Subscription):
    save("subscriptions", dict(subscription.model_dump(), created_at=datetime.now(timezone.utc).isoformat()))
    return {"saved": True}

if not os.getenv("VERCEL"):
    app.mount("/", StaticFiles(directory=ROOT / "public", html=True), name="website")
