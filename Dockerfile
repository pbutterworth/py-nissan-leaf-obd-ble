FROM python:3.11-slim

WORKDIR /app

# Install test dependencies (cached until this line changes)
RUN pip install --no-cache-dir pytest pytest-cov

# Copy metadata files to cache package dep installation separately
COPY pyproject.toml README.md ./
RUN mkdir -p src/py_nissan_leaf_obd_ble && \
    touch src/py_nissan_leaf_obd_ble/__init__.py && \
    pip install --no-cache-dir -e .

# Copy full source (changes often, but no pip install triggered here)
# At runtime the docker-compose volume mount overlays this with live source
COPY . .

CMD ["pytest", "-v"]
