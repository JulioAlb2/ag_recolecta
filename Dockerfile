FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY domain ./domain
COPY services ./services
COPY api ./api

ENV AG_HOST=0.0.0.0
ENV AG_PORT=8001

EXPOSE 8001

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8001"]
