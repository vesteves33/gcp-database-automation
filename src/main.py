from fastapi import FastAPI

from routes.cloud_sql_routes import router

app = FastAPI(
    title="Automação de controle de instâncias do Cloud SQL",
    description="API para ligar e desligar instâncias do Cloud SQL usando a API do Google Cloud.",
    version="1.0.0",
)

app.include_router(router)



