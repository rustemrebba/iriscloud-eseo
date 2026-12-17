"""IrisCloud : catalogue de fleurs et statistiques descriptives."""
import csv
from pathlib import Path
from statistics import mean
from time import perf_counter
from typing import Annotated, Literal

from fastapi import FastAPI, Query, Request
from fastapi.responses import Response
from prometheus_client import CollectorRegistry, Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

DATA = Path(__file__).resolve().parents[1] / "data" / "iris.csv"
MEASURES = ("sepal_length_cm", "sepal_width_cm", "petal_length_cm", "petal_width_cm")
Species = Literal["setosa", "versicolor", "virginica"]


def load_flowers(path=DATA):
    with path.open(encoding="utf-8", newline="") as file:
        return tuple({"species": row["species"], **{key: float(row[key]) for key in MEASURES}}
                     for row in csv.DictReader(file))


FLOWERS = load_flowers()
if not FLOWERS:
    raise RuntimeError("Le jeu de données est vide.")

app = FastAPI(title="IrisCloud", version="1.0.0", description="Explorer les mesures des iris et comparer leurs espèces.")
registry = CollectorRegistry()
requests = Counter("http_requests_total", "Nombre de requêtes métier", ["method", "route", "status"], registry=registry)
durations = Histogram("http_request_duration_seconds", "Durée de traitement des requêtes métier en secondes",
                      ["method", "route"], buckets=(.0005, .001, .0025, .005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5), registry=registry)
BUSINESS = {"/flowers", "/stats"}
# Initialiser les séries usuelles, y compris les erreurs, avant le premier scrape.
for route in sorted(BUSINESS):
    for status in ("200", "422", "500"):
        requests.labels("GET", route, status)
    durations.labels("GET", route)


@app.middleware("http")
async def observe(request: Request, call_next):
    # Les chemins reconnus sont bornés : jamais de paramètres ni d'URL brute dans les labels.
    route = request.url.path
    if route not in BUSINESS or request.method != "GET":
        return await call_next(request)
    start = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        requests.labels("GET", route, str(status)).inc()
        durations.labels("GET", route).observe(perf_counter() - start)


def selected(species=None):
    return [flower for flower in FLOWERS if species is None or flower["species"] == species]


@app.get("/flowers", summary="Lister les fleurs (filtre et pagination)")
def flowers(species: Species | None = None,
            limit: Annotated[int, Query(ge=1, le=50)] = 10,
            offset: Annotated[int, Query(ge=0)] = 0):
    rows = selected(species)
    page = rows[offset:offset + limit]
    return {"species": species, "total": len(rows), "limit": limit, "offset": offset,
            "returned": len(page), "items": page}


@app.get("/stats", summary="Calculer les statistiques sur les mesures")
def stats(species: Species | None = None):
    rows = selected(species)
    return {"species": species, "count": len(rows),
            "averages_cm": {key.removesuffix("_cm"): round(mean(row[key] for row in rows), 3) for key in MEASURES}}


@app.get("/health", tags=["Technique"])
def health():
    return {"status": "ok", "records": len(FLOWERS)}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(registry), headers={"Content-Type": CONTENT_TYPE_LATEST})
