FROM python:3.13.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY src/ src/
COPY config/ config/
COPY tests/ tests/
COPY main.py .
CMD ["python", "main.py", "--hibrido"]
