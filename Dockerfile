# PitWall AI website (React front end + JSON API) for Google Cloud Run.
# Built by Cloud Build from this folder: `make deploy` (see README / Makefile). The FIA index is copied into the
# image, which stays private in your Google project: nothing is published.

# ---- 1. build the React front end
FROM node:22-slim AS web
WORKDIR /web
COPY app/web/package*.json ./
RUN npm install --no-audit --no-fund
COPY app/web/ ./
RUN npm run build

# ---- 2. Python API (CPU-only torch keeps the image small)
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 HF_HOME=/srv/hf
WORKDIR /srv
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install "faiss-cpu>=1.8,<1.16" "rank-bm25>=0.2.2" "sentence-transformers>=3.0" "transformers>=4.44" \
        "numpy>=1.26" "scikit-learn>=1.4" "groq>=0.11" "httpx>=0.27" "python-dotenv>=1.0" "pypdf>=4.2" "tqdm>=4.66" \
        fastapi "uvicorn[standard]"
# download the embedding model at build time, not at the first question
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('intfloat/multilingual-e5-small')"

COPY src/ src/
COPY app/api.py app/api.py
COPY data/index/ data/index/
COPY --from=web /web/dist app/web/dist

CMD exec uvicorn --app-dir app api:api --host 0.0.0.0 --port ${PORT:-8080}
