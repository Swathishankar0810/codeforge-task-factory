FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /repo

RUN git clone https://github.com/pallets/click.git . \
 && git checkout 874ca2bc1c30d93a4ac6e36a15ed685eafe89097

RUN pip install --no-cache-dir -e . && pip install --no-cache-dir pytest
