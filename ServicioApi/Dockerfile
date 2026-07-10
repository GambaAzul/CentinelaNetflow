FROM python:3.11-slim
WORKDIR /app
COPY Requisitos.txt /app/Requisitos.txt
RUN pip install --no-cache-dir -r /app/Requisitos.txt
COPY . /app
EXPOSE 8000
CMD ["sh", "-c", "uvicorn Inicio:aplicacion --host 0.0.0.0 --port ${PORT:-8000}"]