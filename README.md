# Nova Retail Backend

API REST construida con **FastAPI** que expone las métricas clave del negocio Dicsys Nova Retail.

> **Nota para Evaluadores**: Los datos expuestos por esta API han sido pre-extraídos desde Google BigQuery y se sirven de forma estática para facilitar la evaluación sin requerir configuración de credenciales de Google Cloud en sus entornos.

## Requisitos

- Docker instalado

## Cómo levantar el contenedor

### 1. Construir la imagen

```bash
docker build -t nova-retail-backend .
```

### 2. Ejecutar el contenedor

```bash
docker run -d -p 8000:8000 --name nova-retail nova-retail-backend
```

### 3. Verificar que está funcionando

```bash
curl http://localhost:8000/health
```

## Endpoints disponibles

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/` | Estado del servicio |
| GET | `/health` | Health check |
| GET | `/metrics/...` | Métricas del negocio |

La documentación interactiva completa está en: [http://localhost:8000/docs](http://localhost:8000/docs)
