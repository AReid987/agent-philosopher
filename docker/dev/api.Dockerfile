FROM python:3.11-slim

WORKDIR /app

# Install PDM
RUN pip install pdm

# Copy PDM files
COPY pyproject.toml pdm.lock* ./

# Install dependencies
RUN pdm install --no-self

# Copy application code
COPY . .

# Run the application
CMD ["pdm", "run", "uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
