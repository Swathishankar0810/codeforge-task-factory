FROM python:3.11-slim

# Install system dependencies & git
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    build-essential \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /repo

# Clone pallets/click and checkout starting base commit
RUN git clone https://github.com/pallets/click.git . \
 && git checkout 874ca2bc1c30d93a4ac6e36a15ed685eafe89097

# Install click in editable mode and pytest test runner
RUN pip install --no-cache-dir -e . && pip install --no-cache-dir pytest
