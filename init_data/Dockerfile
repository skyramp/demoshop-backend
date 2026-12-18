ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim AS base

WORKDIR /init_data

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app_data.json .
COPY load_data.py .

CMD ["python3", "load_data.py"]