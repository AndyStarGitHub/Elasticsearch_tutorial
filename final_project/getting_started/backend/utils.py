import time

from elasticsearch import Elasticsearch
from loguru import logger


def get_es_client(max_retries=1, sleep_time=0) -> Elasticsearch:
    i = 0
    while i < max_retries:
        try:
            es = Elasticsearch("http://localhost:9200", request_timeout=120)
            client_info = es.info()
            logger.info("Приєднався до еластичного пошуку!")
            logger.info(f"Cluster info:\n{client_info}")
            return es
        except Exception:
            logger.info("Не можу приєднатись до еластичного пошуку, пробую ще...")
            time.sleep(sleep_time)
            i += 1

    raise ConnectionError("Не зміг приєднатись до еластичного пошуку за кілька спроб.")
