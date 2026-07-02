from fastapi import APIRouter, Depends
from google.cloud import bigquery
from app.database import get_bq_client

router = APIRouter(
    prefix="/metrics",
    tags=["Métricas Nova Retail"]
)

@router.get("/customer-lifetime-value")
def get_clv(client: bigquery.Client = Depends(get_bq_client)):
    query = """
-- ====================================================================
-- FASE 2: CÁLCULO DE CUSTOMER LIFETIME VALUE
-- Objetivo: Medir el valor económico total retenido por cada cliente.
-- ====================================================================
SELECT
  -- 1. CLV Calculamos por cada cliente los ingresos que dejaron a NovaRetail.
  customer_id,
  ROUND(SUM((quantity * unit_price) * (1 - discount)), 2) AS total_revenue_by_customer,
  -- 2. Cantidad de ordenes
  COUNT(DISTINCT order_id) AS total_orders_by_customer,
  -- 3. Ticket promedio.
  ROUND(
    SAFE_DIVIDE(SUM((quantity * unit_price) * (1 - discount)), COUNT(DISTINCT order_id)),
    2
  ) AS avg_ticket_by_customer,
  
  FROM `crt_nova_retail.fact_sales`
  GROUP BY customer_id
  ORDER BY total_revenue_by_customer DESC;


-- ====================================================================
-- FASE 2: CÁLCULO DE TASA DE RETENCIÓN POR COHORTE DE REGISTRO
-- Objetivo: Medir cuántos clientes regresan según su mes de alta.
-- ====================================================================
WITH cte_cohorte_clientes AS (
  SELECT
  -- 1. Obtenemos la fecha de registro de cada cliente.
    customer_id,
    DATE_TRUNC(registration_date, MONTH) AS mes_registro
    FROM `crt_nova_retail.dim_customer`
),
compra_clientes AS (
  -- 2. Obtenemos la fecha de compra de cada cliente.
  SELECT DISTINCT
    fv.customer_id,
    DATE_TRUNC(d.full_date, MONTH) AS mes_compra
    FROM `crt_nova_retail.fact_sales` fv
    JOIN `crt_nova_retail.dim_time` d ON fv.date_key = d.date_key
),
act_cohorte AS(
  -- 3. Cruzamos las cohortes con sus compras para calcular la "distancia en meses"
  SELECT
    cte.customer_id,
    com.mes_compra,
    cte.mes_registro,
    DATE_DIFF(com.mes_compra, cte.mes_registro, MONTH) AS mes_distancia
    FROM compra_clientes com
    JOIN cte_cohorte_clientes cte ON com.customer_id = cte.customer_id
    WHERE com.mes_compra >= cte.mes_registro OR com.mes_compra IS NULL
),
metricas_finales AS (
  -- 4. Contamos el tamaño inicial de la cohorte y cuántos volvieron en cada mes relativo
  -- Agrupamos calculando denominadores reales vs numeradores únicos
  SELECT
    c.mes_registro,
    -- Contamos el total real de clientes que se registraron en ese mes (Denominador Inamovible)
    COUNT(DISTINCT c.customer_id) AS total_clientes_registrados,
    
    -- Contamos cuántos de ESOS registrados registran actividad en Mes 1 y Mes 2
    COUNT(DISTINCT CASE WHEN a.mes_distancia = 1 THEN a.customer_id END) AS volvieron_mes_1,
    COUNT(DISTINCT CASE WHEN a.mes_distancia = 2 THEN a.customer_id END) AS volvieron_mes_2
  FROM cte_cohorte_clientes c
  LEFT JOIN act_cohorte a ON c.customer_id = a.customer_id AND c.mes_registro = a.mes_registro
  GROUP BY c.mes_registro
)
SELECT
  FORMAT_DATE('%Y-%m', mes_registro) AS cohorte_mes_registro,
  total_clientes_registrados AS tamanio_cohorte,
  
  -- Calculamos los porcentajes de retención (CRR) de forma segura
  ROUND(SAFE_DIVIDE(volvieron_mes_1, total_clientes_registrados) * 100, 2) AS tasa_retencion_mes_1_pct,
  ROUND(SAFE_DIVIDE(volvieron_mes_2, total_clientes_registrados) * 100, 2) AS tasa_retencion_mes_2_pct
FROM metricas_finales
ORDER BY mes_registro DESC
LIMIT 10;
    """
    
    try:
        query_job = client.query(query)
        results = query_job.result()
        
        # Formateamos el resultado de BigQuery a una lista de diccionarios JSON
        metrics = [dict(row) for row in results]
        return {"metric": "Top 10 CLV Customers", "data": metrics}
        
    except Exception as e:
        return {"error": f"Error al ejecutar la consulta: {str(e)}"}

@router.get("/profit-margin-by-category")
def get_profit_margin(client: bigquery.Client = Depends(get_bq_client)):
    query = """
    -- ===============================================================================
-- FASE 2: CÁLCULO DE MARGEN DE GANANCIA POR CATEGORIA
-- Objetivo: Medir que tan rentable es cada tipo de producto que vende NovaRetial.
-- ===============================================================================
WITH ingreso_neto_por_categoria AS (
  -- 1. Calculamos el ingreso neto por cada categoria.
  SELECT 
    dp.category,
    SUM((fs.quantity * fs.unit_price) * (1 - fs.discount)) AS ingreso_neto,
    SUM(fs.quantity * dp.cost) AS costo_total
    FROM `crt_nova_retail.fact_sales` fs
    JOIN `crt_nova_retail.dim_products` dp ON fs.product_id = dp.product_id
GROUP BY dp.category
),
ganancia_bruta AS (
  -- 2. Calculamosm la ganancia bruta.
  SELECT
    category,
    ingreso_neto,
    costo_total,
    ROUND(ingreso_neto - costo_total, 2) AS ganancia_bruta_col
  FROM ingreso_neto_por_categoria
),
margen_porcentual AS (
  -- 3. Calculamos el margen porcentual.
  SELECT
    category,
    ROUND(
      SAFE_DIVIDE(ganancia_bruta_col, ingreso_neto) * 100,
      2
    ) AS margen_porc
    FROM ganancia_bruta
)
SELECT
  category,
  margen_porc
  FROM margen_porcentual
  ORDER BY margen_porc DESC;
    
    
    """
    try:
        query_job = client.query(query)
        results = query_job.result()
        
        # Formateamos el resultado de BigQuery a una lista de diccionarios JSON
        metrics = [dict(row) for row in results]
        return {"metric": "Profit Margin by Category", "data": metrics}
        
    except Exception as e:
        return {"error": f"Error al ejecutar la consulta: {str(e)}"}

@router.get("/lead-time-by-shipment")
def get_lead_time(client: bigquery.Client = Depends(get_bq_client)):
    query = """
    WITH lead_time_por_envio AS (
  -- 1. Calculamos la diferencia de días para cada envío individual
  SELECT
    shipment_id,
    carrier,
    region,
    DATE_DIFF(delivery_date, shipment_date, DAY) AS lead_time_days
  FROM `crt_nova_retail.dim_logistics`
  WHERE delivery_date IS NOT NULL AND shipment_date IS NOT NULL
)

SELECT
  carrier AS transportista,
  region AS region_entrega,
  -- 2. Contamos el total de despachos realizados
  COUNT(DISTINCT shipment_id) AS total_envios,
  -- 3. Usamos AVG para simplificar el promedio de días de forma óptima
  ROUND(AVG(lead_time_days), 2) AS avg_lead_time_days
FROM lead_time_por_envio
GROUP BY carrier, region
ORDER BY avg_lead_time_days DESC;
    
    """
    try:
        query_job = client.query(query)
        results = query_job.result()
        
        # Formateamos el resultado de BigQuery a una lista de diccionarios JSON
        metrics = [dict(row) for row in results]
        return {"metric": "Lead Time by Product", "data": metrics}
        
    except Exception as e:
        return {"error": f"Error al ejecutar la consulta: {str(e)}"}