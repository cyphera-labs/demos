FROM python:3.12-slim
RUN pip install --quiet pykmip
WORKDIR /app
COPY client.py .
CMD ["python3", "client.py"]
