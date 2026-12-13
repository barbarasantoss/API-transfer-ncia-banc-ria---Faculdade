from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import Base, engine
from app.routers import accounts, transfers


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Cria todas as tabelas no banco de dados ao iniciar a aplicação."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="API de Transferência entre Contas Bancárias",
    description="API RESTful para cadastro de contas, consulta de saldo e transferências com idempotência.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(accounts.router)
app.include_router(transfers.router)
