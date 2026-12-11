import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db

# Importa a aplicação, a Base dos modelos e a função get_db original do seu projeto
from main import app

# 1. CONFIGURAÇÃO DO BANCO DE DADOS DE TESTE (SQLite em memória)
# Usamos StaticPool para manter o mesmo banco em memória ativo durante toda a execução do teste
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine_test = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine_test)


# 2. FIXTURE DO PYTEST (Prepara e limpa o banco automaticamente antes e depois de cada teste)
@pytest.fixture(autouse=True)
def preparar_banco():
    # Cria todas as tabelas (ex: condutores) no banco de teste
    Base.metadata.create_all(bind=engine_test)

    # Função substituta que entrega a sessão do banco de teste em vez do MySQL real
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    # Sobrescreve a dependência get_db do FastAPI
    app.dependency_overrides[get_db] = override_get_db

    yield  # Executa o teste neste ponto

    # Limpa as tabelas e restaura as dependências após o término de cada teste
    Base.metadata.drop_all(bind=engine_test)
    app.dependency_overrides.clear()


# Inicializa o cliente de testes conectado à aplicação
client = TestClient(app)

# Dados padrão válidos baseados no schema CondutorCreate
CONDUTOR_EXEMPLO = {
    "nome": "João da Silva",
    "cpf": "123.456.789-00",
    "cnh": "12345678900",
    "categoria_cnh": "AB",
    "ativo": True,
}


# --- TESTES DAS ROTAS ---


def test_criar_condutor_sucesso():
    # Envia POST para cadastrar um condutor válido
    response = client.post("/condutores/", json=CONDUTOR_EXEMPLO)
    dados = response.json()

    # Valida status 201 (Created) e se os dados retornados batem com o enviado + ID gerado
    assert response.status_code == 201
    assert dados["id"] == 1
    assert dados["nome"] == CONDUTOR_EXEMPLO["nome"]
    assert dados["cpf"] == CONDUTOR_EXEMPLO["cpf"]


def test_bloquear_cpf_ou_cnh_duplicado():
    # Cadastra o primeiro condutor
    client.post("/condutores/", json=CONDUTOR_EXEMPLO)

    # Tenta cadastrar exatamente o mesmo CPF e CNH novamente
    response = client.post("/condutores/", json=CONDUTOR_EXEMPLO)

    # Deve retornar erro 400 conforme regra definida no routes.py
    assert response.status_code == 400
    assert response.json()["detail"] == "CPF ou CNH já cadastrado."


def test_listar_condutores():
    # Cadastra um condutor para a lista não vir vazia
    client.post("/condutores/", json=CONDUTOR_EXEMPLO)

    # Busca a lista completa
    response = client.get("/condutores/")
    lista = response.json()

    assert response.status_code == 200
    assert len(lista) == 1
    assert lista[0]["nome"] == "João da Silva"


def test_buscar_condutor_por_id():
    # Cria o condutor e pega o ID gerado
    criado = client.post("/condutores/", json=CONDUTOR_EXEMPLO).json()
    condutor_id = criado["id"]

    # Busca pelo ID específico
    response = client.get(f"/condutores/{condutor_id}")

    assert response.status_code == 200
    assert response.json()["cnh"] == CONDUTOR_EXEMPLO["cnh"]


def test_buscar_condutor_inexistente_retorna_404():
    # Tenta buscar um ID que não existe no banco
    response = client.get("/condutores/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Condutor não encontrado."


def test_atualizar_condutor():
    # Cria o condutor
    criado = client.post("/condutores/", json=CONDUTOR_EXEMPLO).json()
    condutor_id = criado["id"]

    # Envia PUT atualizando apenas nome e categoria (conforme CondutorUpdate)
    novos_dados = {"nome": "João Silva Sauro", "categoria_cnh": "AE"}
    response = client.put(f"/condutores/{condutor_id}", json=novos_dados)
    atualizado = response.json()

    assert response.status_code == 200
    assert atualizado["nome"] == "João Silva Sauro"
    assert atualizado["categoria_cnh"] == "AE"
    # Garante que os campos não enviados (como CPF) permaneceram intactos
    assert atualizado["cpf"] == CONDUTOR_EXEMPLO["cpf"]


def test_deletar_condutor():
    # Cria o condutor
    criado = client.post("/condutores/", json=CONDUTOR_EXEMPLO).json()
    condutor_id = criado["id"]

    # Deleta o condutor e valida o status 204 (No Content)
    response_delete = client.delete(f"/condutores/{condutor_id}")
    assert response_delete.status_code == 204

    # Confirma que tentar buscá-lo novamente agora retorna 404
    response_get = client.get(f"/condutores/{condutor_id}")
    assert response_get.status_code == 404
