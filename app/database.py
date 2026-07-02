import os
from google.cloud import bigquery
from fastapi import HTTPException

def get_bq_client():
    creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not creds_path:
        raise HTTPException(
            status_code=500,
            detail="La variable de entorno GOOGLE_APPLICATION_CREDENTIALS no está definida."
        )
    try:
        # Inicializa el cliente usando las credenciales del entorno
        client = bigquery.Client()
        return client
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Error al conectar con Google BigQuery: {str(e)}"
        )
