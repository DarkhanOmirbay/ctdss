FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLCONFIGDIR=/tmp/matplotlib
COPY pyproject.toml README.md constraints-tested.txt ./
COPY scout ./scout
RUN pip install --no-cache-dir -c constraints-tested.txt -e '.[api]'
COPY web ./web
COPY scripts ./scripts
COPY reports ./reports
EXPOSE 8005
CMD ["uvicorn", "scout.api:app", "--host", "0.0.0.0", "--port", "8005"]
