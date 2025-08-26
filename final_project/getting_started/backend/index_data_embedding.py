import json
import torch
from typing import List

from loguru import logger

from config import INDEX_NAME_EMBEDDING
from elasticsearch import Elasticsearch
from tqdm import tqdm
from sentence_transformers import SentenceTransformer

import sys
import os


from final_project.getting_started.backend.utils import get_es_client


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))


def index_data(documents: List[dict], model: SentenceTransformer):
    es = get_es_client(max_retries=5, sleep_time=5)
    _ = create_index(es=es)
    _ = insert_documents(es=es, documents=documents, model=model)

    logger.info(
        f"Індексовано {len(documents)} документів в індекс еластичного "
        f'пошуку ембедінґ "{INDEX_NAME_EMBEDDING}"'
    )


def create_index(es: Elasticsearch) -> dict:
    index_name = INDEX_NAME_EMBEDDING
    _ = es.indices.delete(index=index_name, ignore_unavailable=True)
    return es.indices.create(
        index=index_name,
        mappings={
            "properties": {
                "embedding": {
                    "type": "dense_vector",
                }
            }
        },
    )


def insert_documents(
    es: Elasticsearch, documents: List[dict], model: SentenceTransformer
) -> dict:
    operations = []
    for document in tqdm(documents, total=len(documents), desc="Indexing documents"):
        operations.append({"index": {"_index": INDEX_NAME_EMBEDDING}})
        operations.append(
            {
                **document,
                "embedding": model.encode(
                    document["explanation"], batch_size=64, show_progress_bar=False
                ),
            }
        )
    return es.bulk(operations=operations)


if __name__ == "__main__":
    with open("../../../data/apod.json") as f:
        documents = json.load(f)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device=device)
    index_data(documents=documents, model=model)
