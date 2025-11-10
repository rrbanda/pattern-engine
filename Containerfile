# Production-grade Containerfile for Pattern Engine
# Using Red Hat Universal Base Image 9 with Python 3.13

FROM registry.access.redhat.com/ubi9/python-313:latest

# Production environment variables
ENV APP_HOME=/opt/app-root/src/pattern-engine \
    PYTHONPATH=/opt/app-root/src/pattern-engine \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8

# Create application user (OpenShift compatible - random UID, GID 0)
USER root

RUN mkdir -p ${APP_HOME} && \
    chgrp -R 0 ${APP_HOME} && \
    chmod -R g=u ${APP_HOME}

# Set working directory
WORKDIR ${APP_HOME}

# Copy requirements first for better Docker layer caching
COPY --chown=1001:0 requirements.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code (excluding venv and other unnecessary files)
COPY --chown=1001:0 src/ ./src/
COPY --chown=1001:0 scripts/ ./scripts/
COPY --chown=1001:0 main.py ./
COPY --chown=1001:0 langgraph.json ./
COPY --chown=1001:0 config.yaml ./config/config-template.yaml

# Create directories for runtime data with proper permissions
RUN mkdir -p ./data/patterns ./outputs/decisions ./outputs/metrics ./logs ./config && \
    chgrp -R 0 ./data ./outputs ./logs ./config && \
    chmod -R g=u ./data ./outputs ./logs ./config

# Set proper permissions for OpenShift SCC compatibility
RUN chgrp -R 0 /opt/app-root && \
    chmod -R g=u /opt/app-root

# Switch to non-root user
USER 1001

# Health check endpoint (LangGraph server provides /)
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:2024/', timeout=5)" || exit 1

# Expose port for LangGraph development server
EXPOSE 2024

# Default command (can be overridden in OpenShift deployment)
# Note: --host 0.0.0.0 is required for container networking
CMD ["langgraph", "dev", "--host", "0.0.0.0", "--port", "2024", "--no-browser", "--config", "langgraph.json"]

