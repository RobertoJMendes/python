from sqlalchemy import Column, Integer, String, Boolean
from database import Base

# Define a representação da tabela 'condutores' no banco de dados MySQL
class CondutorDB(Base):
    __tablename__ = "condutores"  # Nome exato da tabela que será criada no MySQL

    # Colunas da tabela:
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)  # Chave primária auto-incremental
    nome = Column(String(150), nullable=False)                              # Texto obrigatório de até 150 caracteres
    cpf = Column(String(14), unique=True, index=True, nullable=False)       # Único no banco e indexado para buscas rápidas
    cnh = Column(String(11), unique=True, index=True, nullable=False)       # Único no banco e indexado
    categoria_cnh = Column(String(5), nullable=False)                       # Ex: A, B, AB, C, D, E
    ativo = Column(Boolean, default=True)                                   # Status do condutor (começa como True/1)
