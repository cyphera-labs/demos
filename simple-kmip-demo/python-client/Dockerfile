# PyKMIP requires Python 3.11 — ssl.wrap_socket removed in 3.12
FROM python:3.11-slim
RUN pip install --quiet pykmip
WORKDIR /app
COPY client.py .
CMD ["python3", "client.py"]
