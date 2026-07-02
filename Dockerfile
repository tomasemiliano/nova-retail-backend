FROM python:3.10-slim

WORKDIR /app

# Instalamos dependencias primero para aprovechar el cache de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el código fuente (credentials.json está excluido por .dockerignore)
COPY app/ ./app/

EXPOSE 8000

# Las credenciales de Google se inyectan en tiempo de ejecución con:
#   docker run -v /ruta/local/credentials.json:/run/secrets/credentials.json \
#              -e GOOGLE_APPLICATION_CREDENTIALS=/run/secrets/credentials.json \
#              nova-retail-backend
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]