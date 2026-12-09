# KLAX
A collection-led surface catalogue for Tesela and Selaasa. Dealers and designers can select a material, describe a project and submit an enquiry. The server confirms successful storage with a reference.

## Run locally
Use Python 3.12. From the repository root:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn api.index:app --reload
```

Open http://127.0.0.1:8000 and choose Contact. On Windows, activate the environment with `.venv\Scripts\activate`. The first submission creates `var/enquiries.sqlite`. Set KLAX_DATABASE to change its location.

## Project structure
| Path | Responsibility |
|---|---|
| public/index.html | Original KLAX storefront, responsive layouts and room visualiser |
| public/assets | Source photography, swatches and two downloadable web catalogues |
| public/enquiries.js | Form validation feedback, catalogue selection, submission and receipt |
| api/index.py | FastAPI routes, server validation and persistence |
| database/catalog.sqlite | Nine reference sheets extracted from the supplied website |
| database/*.sql | Table definitions |
| prototype/index.html | Interactive mid-fidelity study, usable by opening the file directly |
| docs/database.md | Data dictionary, relationships and readback instructions |
| vercel.json | Routes API requests to the server and packages the database |

## Vercel
The project serves the public directory and runs the API as a Python Function. Connect a **private Vercel Blob store** and expose its BLOB_READ_WRITE_TOKEN to the production function before deploying. SQLite supplies catalogue reads. New submissions use private records in Blob on Vercel, so visitor data survives a function restart. Local development uses a writable SQLite database. Public routes contain no enquiry or subscriber listing.

## Demo
1. Open Contact and choose Tesela. Select Marble · 5502.
2. Enter sample contact details and a project message. Submit and note the KLX reference.
3. Retrieve the row locally using the query in docs/database.md. In a Vercel deployment, find the matching object in the project's private store.
4. Subscribe the same email address twice. Verify that there is one subscriber record.
5. Open the mid-fidelity study to compare the earlier two-card flow with the final design.

The update form records interest. Email delivery and a staff dashboard are outside this implementation.
