"""Run from the project root with python docs/check.py."""
from pathlib import Path
import os
import sqlite3
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from api.index import app

with TemporaryDirectory() as directory:
    os.environ["KLAX_DATABASE"] = str(Path(directory) / "test.sqlite")
    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        assert len(client.get("/api/sheets").json()) == 9
        rows = client.get("/api/sheets?collection=Tesela").json()
        assert rows and all(row["collection"] == "Tesela" for row in rows)
        sample = dict(name="Studio Sample", email="Studio@Example.com", phone="9876501234",
                      state="Maharashtra", city="Mumbai", collection="Tesela", sheet_code="5502",
                      message="Sample for a reception wall")
        valid = client.post("/api/enquiries", json=sample)
        assert valid.status_code == 201
        reference = valid.json()["reference"]
        for invalid in ({"name": " "}, {"email": "wrong"}, {"phone": "--- ---"}, {"sheet_code": "absent"},
                        {"collection": "Selaasa"}, {"message": "x" * 601}):
            assert client.post("/api/enquiries", json=sample | invalid).status_code == 422
        for email in ("Studio@Example.com", "studio@example.com"):
            assert client.post("/api/subscriptions", json={"email": email}).status_code == 200
        assert client.get("/api/enquiries").status_code in (404, 405)
    with sqlite3.connect(os.environ["KLAX_DATABASE"]) as db:
        assert db.execute("SELECT collection,sheet_code FROM enquiries WHERE reference=?", (reference,)).fetchone() == ("Tesela", "5502")
        assert db.execute("SELECT count(*) FROM subscriptions").fetchone() == (1,)
    print("PASS: 9 catalogue rows, collection filter, enquiry receipt and database readback, "
          "6 invalid enquiries, duplicate subscriber handling and private enquiry list.")
