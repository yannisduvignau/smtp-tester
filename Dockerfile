# Multi-stage Dockerfile for smtp-tester
FROM python:3.11-slim as builder

# Set working directory
WORKDIR /app

# Install build dependencies
RUN pip install --no-cache-dir build

# Copy only files needed for build
COPY pyproject.toml setup.py README.md LICENSE ./
COPY src/ ./src/

# Build the package
RUN python -m build

# Final stage
FROM python:3.11-slim

# Metadata
LABEL maintainer="Yannis Duvignau <yduvignau@snapp.fr>"
LABEL description="smtp-tester - Battle-test any SMTP server in seconds"
LABEL version="1.0.0"

# Set working directory
WORKDIR /app

# Copy the built package from builder
COPY --from=builder /app/dist/*.whl /tmp/

# Install the package
RUN pip install --no-cache-dir /tmp/*.whl && \
    rm -rf /tmp/*.whl

# Create non-root user
RUN useradd -m -u 1000 smtpuser && \
    chown -R smtpuser:smtpuser /app

# Switch to non-root user
USER smtpuser

# Set entrypoint
ENTRYPOINT ["smtp-tester"]

# Default command (can be overridden)
CMD ["--help"]
