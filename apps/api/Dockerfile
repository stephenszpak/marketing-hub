FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/workspace

WORKDIR /workspace

# Install Python dependencies
COPY apps/api/requirements.txt /workspace/apps/api/requirements.txt
RUN pip install --upgrade pip && \
    pip install -r /workspace/apps/api/requirements.txt

# Copy app sources (kept minimal; compose also mounts volume in dev)
COPY apps /workspace/apps

EXPOSE 8000

# Default command provided by docker-compose.yml

