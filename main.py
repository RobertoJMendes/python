# main.py
import os
import uvicorn
from fastapi import FastAPI
from dotenv import load_dotenv
from database import engine, Base
from routes import router as condutores_router
from fastapi.middleware.cors import CORSMiddleware


# Carrega as variáveis do arquivo .env
load_dotenv()

# Lê a porta configurada no .env (usa 8080 como padrão)
PORT = int(os.getenv("PORT", 8080))

# Cria automaticamente no MySQL todas as tabelas herdadas de 'Base' caso ainda não existam
Base.metadata.create_all(bind=engine)

# Inicializa a aplicação FastAPI com título personalizado para o Swagger (/docs)
app = FastAPI(title="CRUD de Condutores - MySQL")

# Adicione logo após criar o 'app = FastAPI(...)'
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
