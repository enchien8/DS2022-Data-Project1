FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt etl.py ./
COPY data/ data/
COPY expected/ expected/
COPY tests/ tests/
CMD ["python", "etl.py"]
