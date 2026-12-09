# KLAX database and persistence
The public material catalogue contains nine reference sheets. Separate private records hold enquiries and newsletter requests.

| Entity | Field | Type and rule | Purpose |
|---|---|---|---|
| sheets | code | TEXT, primary key | Printed design code, including hyphens |
| sheets | collection, name, finish | Required TEXT | Collection filter and human-readable description |
| enquiries | reference | TEXT, primary key | KLX receipt identifier |
| enquiries | created_at | Required TEXT | ISO 8601 UTC timestamp |
| enquiries | name, email, phone | Required TEXT | Follow-up details. Email is normalised to lowercase |
| enquiries | state, city | Required TEXT | Project location |
| enquiries | collection | Required TEXT, enumerated | Tesela, Selaasa or Both collections |
| enquiries | sheet_code | Optional TEXT, defaults to empty | Selected catalogue code |
| enquiries | message | TEXT, up to 600 characters | Project brief |
| subscriptions | email | TEXT, primary key | One entry per normalised address |
| subscriptions | created_at | Required TEXT | Request timestamp |

A sheet can be associated with many enquiries. A general enquiry can omit the code. The service checks the collection/code combination against the catalogue before storage. The read-only catalogue and writable records use separate databases, so the relationship is enforced by the API.

## Read a saved record locally
Run Python from the project root:

```python
import sqlite3
with sqlite3.connect("var/enquiries.sqlite") as db:
    print(db.execute(
        "SELECT reference, collection, sheet_code, created_at FROM enquiries WHERE reference = ?",
        ("PASTE_YOUR_RECEIPT_HERE",),
    ).fetchone())
    print(db.execute("SELECT count(*) FROM subscriptions").fetchone())
```

## Hosted records
The bundled SQLite catalogue is read-only. On Vercel, each enquiry is a private JSON object at enquiries/REFERENCE.json with the same fields. Subscriber object names use the SHA-256 of the normalised email, so concurrent requests for the same address target one object. A repeated hosted subscription refreshes its timestamp. Locally, a duplicate retains the original timestamp. Staff retrieve production records from the private store using their Vercel account.

## API contract
| Request | Successful response | Validation |
|---|---|---|
| GET /api/sheets?collection=Tesela | 200, array of catalogue rows | Omit collection to retrieve all nine |
| POST /api/enquiries | 201, JSON reference | Required fields, length limits, email structure, phone digits and collection membership |
| POST /api/subscriptions | 200, saved flag | Required email and length limit |

Invalid input returns HTTP 422. The frontend shows a recoverable error when a write cannot be confirmed.
