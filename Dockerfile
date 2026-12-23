
# Base Python environment
FROM python:3.11-slim

# Python runtime configuration
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Working directory inside the container
WORKDIR /workspace

# Install Linux system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libgomp1 \
    libsndfile1 \
    ffmpeg \
    ca-certificates \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy dependencies first for Docker layer caching
COPY requirements.txt .

# Install CPU-only PyTorch
RUN pip install --upgrade pip && \
    pip install torch==2.16.0 \
    --index-url https://download.pytorch.org/whl/cpu

# Install remaining Python dependencies
RUN pip install -r requirements.txt

# Copy application and configuration
COPY app/ ./app/
COPY data/ ./data/
COPY .streamlit/ ./.streamlit/

# Create runtime directories
RUN mkdir -p models outputs vector_store

# Expose Streamlit port
EXPOSE 8501

# Application health check
HEALTHCHECK --interval=30s --timeout=10s \
    --start-period=120s --retries=3 \
    CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Start Streamlit
CMD ["python", "-m", "streamlit", "run", "app/web_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
