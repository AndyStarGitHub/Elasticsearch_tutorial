from pathlib import Path

from fastapi import FastAPI

from loguru import logger
from starlette.middleware.cors import CORSMiddleware
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from final_project.final_code.backend.config import (
    # INDEX_NAME_N_GRAM,
    INDEX_NAME_EMBEDDING,
    INDEX_NAME_RAW,
    # INDEX_NAME_DEFAULT,
)
from final_project.final_code.backend.utils import get_es_client

from sentence_transformers import SentenceTransformer
import torch

LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)
logger.add(LOG_DIR / "main.log")
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = SentenceTransformer("all-MiniLM-L6-v2").to(device)


@app.get("/api/v1/regular_search")
async def regular_search(
    search_query: str, skip: int = 0, limit: int = 10, year: str | None = None
) -> dict:
    logger.info("REGULAR SEARCH STARTED 32")
    es = get_es_client(max_retries=1, sleep_time=0)
    query = {
        "bool": {
            "must": [
                {
                    "multi_match": {
                        "query": search_query,
                        "fields": ["title", "explanation"],
                    }
                }
            ]
        }
    }

    if year:
        query["bool"]["filter"] = [
            {
                "range": {
                    "date": {
                        "gte": f"{year}-01-01",
                        "lte": f"{year}-12-31",
                        "format": "yyyy-MM-dd",
                    }
                }
            }
        ]

    response = es.search(
        # index=INDEX_NAME_N_GRAM,
        index=INDEX_NAME_RAW,
        body={"query": query, "from": skip, "size": limit},
        filter_path=["hits.hits._source", "hits.hits._score", "hits.total"],
    )

    total_hits = get_total_hits(response)
    max_pages = calculate_max_pages(total_hits, limit)

    return {
        "hits": response["hits"].get("hits", []),
        "max_pages": max_pages,
    }


@app.get("/api/v1/semantic_search")
async def semantic_search(
    search_query: str, skip: int = 0, limit: int = 10, year: str | None = None
) -> dict:
    es = get_es_client(max_retries=1, sleep_time=0)
    embedded_query = model.encode(search_query)

    query = {
        "bool": {
            "must": [
                {
                    "knn": {
                        "field": "embedding",
                        "query_vector": embedded_query,
                        "k": 1e4,
                    }
                }
            ]
        }
    }

    if year:
        query["bool"]["filter"] = [
            {
                "range": {
                    "date": {
                        "gte": f"{year}-01-01",
                        "lte": f"{year}-12-31",
                        "format": "yyyy-MM-dd",
                    }
                }
            }
        ]
    response = es.search(
        index=INDEX_NAME_EMBEDDING,
        body={"query": query, "from": skip, "size": limit},
        filter_path=["hits.hits._source", "hits.hits._score", "hits.total"],
    )

    total_hits = get_total_hits(response)
    max_pages = calculate_max_pages(total_hits, limit)

    return {
        "hits": response["hits"].get("hits", []),
        "max_pages": max_pages,
    }


def get_total_hits(response: dict) -> int:
    return response["hits"]["total"]["value"]


def calculate_max_pages(total_hits: int, limit: int) -> int:
    return (total_hits + limit - 1) // limit


@app.get("/api/v1/get_docs_per_year_count/")
async def get_docs_per_year_count(search_query: str) -> dict:

    logger.info("get_docs_per_year_count STARTED 95")
    logger.info(f"search_query 96 = {search_query}")

    try:
        es = get_es_client(max_retries=1, sleep_time=0)

        query = {
            "bool": {
                "must": [
                    {
                        "multi_match": {
                            "query": search_query,
                            "fields": ["title", "explanation"],
                        }
                    }
                ]
            }
        }

        body = {
            "query": query,
            "aggs": {
                "per_year": {
                    "date_histogram": {
                        "field": "date",
                        "calendar_interval": "year",
                        "min_doc_count": 1,
                        "order": {"_key": "asc"},
                    }
                }
            },
            "size": 0,
        }

        response = es.search(
            index=INDEX_NAME_RAW,
            body=body,
            filter_path=["aggregations.per_year.buckets"],
        )

        return {"docs_per_year": extract_docs_per_year_terms(response)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def extract_docs_per_year_terms(response: dict) -> dict:
    buckets = response.get("aggregations", {}).get("per_year", {}).get("buckets", [])
    result = {}
    for b in buckets:
        key_as_string = b.get("key_as_string") or ""
        year = (
            key_as_string[:4] if len(key_as_string) >= 4 else str(b.get("key"))
        )  # fallback
        result[year] = b.get("doc_count", 0)
    return result


@app.exception_handler(Exception)
async def all_unhandled_exceptions(request: Request, exc: Exception):
    return JSONResponse(status_code=500, content={"detail": str(exc)})


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/boom")
def boom():
    raise RuntimeError("test boom")


print("ROUTES:", [(r.path, list(getattr(r, "methods", []))) for r in app.router.routes])
