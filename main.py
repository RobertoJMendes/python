# main.py
import os
from contextlib import asynccontextmanager

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import Base, engine, init_database
from routes import router as condutores_router

# Carrega as variáveis do arquivo .env antes de iniciar o banco e ler configurações
load_dotenv()

# Lê a porta configurada no .env (usa "8080" como padrão em formato string)
PORT = int(os.getenv("PORT", "8080"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Código executado APENAS quando o servidor inicia de verdade (uvicorn)
    init_database()  # 1. Garante que o banco de dados exista no MySQL
    Base.metadata.create_all(bind=engine)  # 2. Cria as tabelas caso ainda não existam
    yield
    # Aqui você pode colocar código de limpeza ao desligar o servidor, se precisar


# Inicializa a aplicação FastAPI conectada ao ciclo de vida (lifespan)
app = FastAPI(
    title="CRUD de Condutores - MySQL",
    lifespan=lifespan,
)

# Configura o CORS logo após criar o 'app' para liberar o acesso do frontend React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, troque "*" pelo domínio real do front
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conecta o grupo de rotas de condutores à aplicação principal
app.include_router(condutores_router)

# Bloco executado apenas quando rodamos diretamente 'python main.py' no terminal
if __name__ == "__main__":
    # Inicia o servidor Uvicorn escutando em todas as interfaces (0.0.0.0) com recarregamento automático (reload=True)
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)
