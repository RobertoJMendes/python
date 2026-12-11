import os  # Permite acessar variáveis de ambiente do sistema operacional
import sys  # Permite encerrar a execução do programa de forma limpa em caso de erro
from urllib.parse import (
    quote_plus,  # Codifica caracteres especiais na senha (ex: @, #, !) para não quebrar a URL
)

from dotenv import load_dotenv  # Importa a função que lê o arquivo .env
from sqlalchemy import (  # Importa o criador de conexão e o interpretador de SQL puro
    create_engine,
    text,
)
from sqlalchemy.exc import (
    OperationalError,  # Importa a exceção específica para falhas de conexão com o banco
)
from sqlalchemy.orm import (  # Importa a base dos modelos (tabelas) e o criador de sessões
    declarative_base,
    sessionmaker,
)

# Carrega as variáveis definidas no arquivo .env para a memória do sistema
load_dotenv()

# Busca as credenciais no .env; se não encontrar, usa os valores padrão à direita
DB_USER = os.getenv("DB_USER", "root")  # Usuário do banco de dados
DB_PASS = quote_plus(
    os.getenv("DB_PASS", "")
)  # Senha do banco (já codificada para formato de URL)
DB_HOST = os.getenv("DB_HOST", "localhost")  # Endereço do servidor MySQL
DB_BASE = os.getenv("DB_BASE", "clkpy")  # Nome do banco de dados que será utilizado


def init_database():
    """Garante que o banco de dados exista antes de iniciar a aplicação."""
    # Monta a string de conexão apenas com o servidor, sem apontar para nenhum banco específico
    server_url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}"

    # Cria um motor (engine) temporário para gerenciar essa conexão inicial
    temp_engine = create_engine(server_url)

    try:
        # Abre uma conexão ativa com o servidor MySQL usando gerenciamento de contexto (with)
        with temp_engine.connect() as conn:
            # Executa o comando SQL puro para criar o banco caso ele ainda não exista
            conn.execute(
                text(
                    f"CREATE DATABASE IF NOT EXISTS `{DB_BASE}` "
                    "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"  # Define suporte completo a acentos e emojis
                )
            )
    except OperationalError as e:
        # Captura falhas de conexão (ex: servidor MySQL desligado ou senha incorreta) sem exibir o traceback gigante
        print(
            f"\n[ERRO DE BANCO DE DADOS] Não foi possível conectar ao MySQL em '{DB_HOST}'."
        )
        print(
            f"Detalhe: {e.orig}\n"
        )  # Exibe apenas a mensagem original e direta retornada pelo driver pymysql
        sys.exit(1)  # Encerra o programa imediatamente com código de erro (1)
    finally:
        # Garante que o motor temporário e suas conexões sejam destruídos da memória, ocorrendo erro ou não
        temp_engine.dispose()


# 1. Executa a função para verificar/criar o banco de dados antes de prosseguir
init_database()

# 2. Monta a URL definitiva apontando diretamente para o banco de dados criado/existente
DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_BASE}"

# Cria o motor principal da aplicação; pool_pre_ping testa se a conexão está viva antes de usá-la
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Cria a fábrica de sessões para realizar consultas (SELECT, INSERT, UPDATE, DELETE) no banco
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Cria a classe base que será herdada por todas as classes que representam tabelas no código
Base = declarative_base()


def get_db():
    """Fornece uma sessão do banco de dados e garante seu fechamento após o uso."""
    db = SessionLocal()  # Abre uma nova sessão isolada para a requisição atual
    try:
        yield db  # Entrega a sessão para quem chamou a função e pausa a execução aqui
    finally:
        db.close()  # Fecha a sessão e devolve a conexão para o pool, mesmo se ocorrer algum erro na rota
