import json
from typing import List
from elasticsearch import Elasticsearch
from loguru import logger
from tqdm import tqdm

import sys
import os


from final_project.getting_started.backend.config import INDEX_NAME_RAW
from final_project.getting_started.backend.utils import get_es_client


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))


def index_data(documents: List[dict]):
    pipeline_id = "apod_pipeline"
    es = get_es_client(max_retries=11, sleep_time=11)

    _ = create_pipeline(es=es, pipeline_id=pipeline_id)
    _ = create_index(es=es)
    _ = insert_documents(es=es, documents=documents, pipeline_id=pipeline_id)

    logger.info(
        f"Індексовано {len(documents)} документів в індекс еластичного "
        f'пошуку "{INDEX_NAME_RAW}"'
    )


def create_pipeline(es: Elasticsearch, pipeline_id: str) -> dict:
    pipeline_body = {
        "description": "Пайплайн, що усуває HTML теги з полів опису і назв",
        "processors": [{"html_strip": {"field": "title"}}],
    }
    return es.ingest.put_pipeline(id=pipeline_id, body=pipeline_body)


def create_index(es: Elasticsearch) -> dict:
    es.indices.delete(index=INDEX_NAME_RAW, ignore_unavailable=True)
    return es.indices.create(index=INDEX_NAME_RAW)


def insert_documents(
    es: Elasticsearch, documents: List[dict], pipeline_id: str
) -> dict:
    operations = []

    for document in tqdm(documents, total=len(documents), desc="Indexing documents"):
        operations.append({"index": {"_index": INDEX_NAME_RAW}})
        operations.append(document)
    return es.bulk(operations=operations, pipeline=pipeline_id)


if __name__ == "__main__":
    with open("../../../data/apod_raw.json") as f:
        documents = json.load(f)

    index_data(documents=documents)
