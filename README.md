# Nova Retail Backend

API REST construida con **FastAPI** que expone las métricas clave del negocio Dicsys Nova Retail, consultando datos desde **Google BigQuery**.

## Requisitos

- Docker instalado
- Un archivo `credentials.json` de una cuenta de servicio de Google Cloud con permisos de lectura sobre el proyecto BigQuery correspondiente.

## ▶️ Cómo levantar el contenedor

### 1. Construir la imagen

```bash
docker build -t nova-retail-backend .
```

> La imagen **no contiene ninguna credencial**. El archivo `credentials.json` se excluye explícitamente mediante `.dockerignore`.

### 2. Ejecutar el contenedor (inyectando credenciales en tiempo de ejecución)

```bash
docker run -d \
  -p 8000:8000 \
  -v /ruta/absoluta/a/credentials.json:/run/secrets/credentials.json \
  -e GOOGLE_APPLICATION_CREDENTIALS=/run/secrets/credentials.json \
  --name nova-retail \
  nova-retail-backend
```

**En Windows (PowerShell):**

```powershell
docker run -d `
  -p 8000:8000 `
  -v C:\ruta\a\credentials.json:/run/secrets/credentials.json `
  -e GOOGLE_APPLICATION_CREDENTIALS=/run/secrets/credentials.json `
  --name nova-retail `
  nova-retail-backend
```

### 3. Verificar que está funcionando

```bash
curl http://localhost:8000/health
```

## 📡 Endpoints disponibles

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Estado del servicio |
| GET | `/health` | Health check |
| GET | `/metrics/...` | Métricas del negocio |

La documentación interactiva completa está en: [http://localhost:8000/docs](http://localhost:8000/docs)

## 🔐 Seguridad de credenciales

Las credenciales de Google Cloud **nunca se incluyen en la imagen Docker**. Se inyectan en tiempo de ejecución mediante:

- **`-v`**: monta el archivo como volumen dentro del contenedor en una ruta segura (`/run/secrets/`)
- **`-e`**: le indica a la librería de Google Cloud dónde encontrar el archivo

Esto significa que:
- Puedes compartir la imagen públicamente sin riesgo
- Cada entorno (evaluador, staging, producción) usa sus propias credenciales
- Las credenciales nunca quedan registradas en el historial de layers de Docker

## Desarrollo local (sin Docker)

```bash
pip install -r requirements.txt

# Linux/Mac
export GOOGLE_APPLICATION_CREDENTIALS=/ruta/a/credentials.json

# Windows PowerShell
$env:GOOGLE_APPLICATION_CREDENTIALS = "C:\ruta\a\credentials.json"

uvicorn app.main:app --reload
```
