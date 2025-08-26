# ElasticSearch_Task

A small project demonstrating how to work with **Elasticsearch** using **Python** and **FastAPI**.  
The project indexes NASA APOD (Astronomy Picture of the Day) dataset, stores it in Elasticsearch, 
and provides REST API endpoints for searching and analytics.
Frontend was provided by the tutorial author.

---

## Tech stack
- Python
- FastAPI
- Elasticsearch
- Docker

---

## Project structure
```text
ElasticSearch_Task/
├── data/
│   └── apod_raw.json              # dataset used for indexing
├── final_project/
│   └── getting_started/
│       ├── frontend/
│       └── backend/
│           ├── main.py                  # FastAPI application with API endpoints
│           ├── utils.py                 # helper functions (Elasticsearch client, retries)
│           ├── index_data.py            # indexes APOD
│           ├── index_data_raw.py        # indexes raw APOD data with HTML tags
│           ├── index_data_embedding.py  # indexes APOD data with embeddings
│           └── config.py                # constants (index names, settings)
├── requirements.txt
└── README.md
```

---

## Installation & Run


### 1. Run Elasticsearch in Docker

```bash
docker run -d --name elasticsearch -p 9200:9200 \
  -e "discovery.type=single-node" \
  docker.elastic.co/elasticsearch/elasticsearch:8.15.0
```


### 2. Clone the repository and install dependencies:

```bash
git clone https://github.com/your-username/ElasticSearch_Task.git
cd ElasticSearch_Task/final_project/getting_started/backend
python -m venv .venv
.venv\Scripts\activate  # for Windows
pip install -r requirements.txt
````


### 3. Index the dataset

```bash
cd final_project/getting_started/backend

python index_data_raw.py
python index_data_ngram.py
python index_data_embedding.py
```


### 4. Start FastAPI server

```bash
fastapi dev main.py

or

uvicorn main:app --reload
```
The server will run at:
http://127.0.0.1:8000

API docs: http://127.0.0.1:8000/docs


### 5. API Endpoints

| Method | Endpoint                          | Description                      |
| ------ | --------------------------------- | -------------------------------- |
| GET    | `/api/v1/regular_search`          | Keyword-based search             |
| GET    | `/api/v1/semantic_search`         | Semantic search using embeddings |
| GET    | `/api/v1/get_docs_per_year_count` | Number of documents per year     |
| GET    | `/api/health`                     | Health check                     |
| GET    | `/boom`                           | Test error endpoint              |



# 6. Start frontend

```bash
cd final_project/getting_started/frontend
npm run serve

The server will run at:
http://127.0.0.1:8080
```


### Notes

Indices used: apod_raw, apod_embedding, apod_n_gram, apod

The project demonstrates both traditional text search and semantic search with embeddings.
