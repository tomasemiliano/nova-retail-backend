from fastapi import FastAPI
from app.routers import metrics

app = FastAPI(
    title="Nova Retail API",
    description="API para exponer métricas clave del proyecto Dicsys Nova Retail",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"status": "online", "project": "Dicsys Nova Retail Backend"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}

app.include_router(metrics.router)
