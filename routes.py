from fastapi import (  # Importa o roteador, exceções HTTP, injeção de dependência e códigos de status
    APIRouter,
    Depends,
    HTTPException,
    status,
)
from sqlalchemy.exc import (
    SQLAlchemyError,  # Importa a classe base de erros do SQLAlchemy (falhas de conexão, constraints, etc.)
)
from sqlalchemy.orm import Session  # Importa a tipagem da sessão do banco de dados

from database import (
    get_db,  # Importa o gerador de sessões criado no arquivo database.py
)
from models import (
    CondutorDB,  # Importa o modelo ORM que representa a tabela de condutores no MySQL
)
from schemas import (  # Importa os schemas Pydantic de entrada e saída de dados
    CondutorCreate,
    CondutorResponse,
    CondutorUpdate,
)

# Cria um roteador para agrupar todas as rotas de condutores sob o prefixo '/condutores' e organizá-las no Swagger
router = APIRouter(prefix="/condutores", tags=["Condutores"])


def _obter_condutor_ou_404(condutor_id: int, db: Session) -> CondutorDB:
    """Função auxiliar interna para evitar repetição da busca por ID e erro 404 nas rotas."""
    # Executa a consulta filtrando pelo ID e retorna o primeiro resultado encontrado (ou None)
    condutor = db.query(CondutorDB).filter(CondutorDB.id == condutor_id).first()

    # Se nenhum registro for encontrado, interrompe a requisição imediatamente com erro 404 (Not Found)
    if not condutor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Condutor não encontrado."
        )

    return condutor  # Retorna o objeto encontrado do banco


# CREATE: Cadastra um novo condutor e retorna status HTTP 201 (Created) com os dados criados
@router.post("/", response_model=CondutorResponse, status_code=status.HTTP_201_CREATED)
def criar_condutor(condutor: CondutorCreate, db: Session = Depends(get_db)):
    # Consulta o banco verificando se o operador '|' (OR) encontra algum registro com o mesmo CPF ou CNH
    existe = (
        db.query(CondutorDB)
        .filter((CondutorDB.cpf == condutor.cpf) | (CondutorDB.cnh == condutor.cnh))
        .first()
    )

    # Se já existir, bloqueia o cadastro retornando status 400 (Bad Request)
    if existe:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="CPF ou CNH já cadastrado."
        )

    # Converte o schema Pydantic validado em dicionário e desempacota (**) para instanciar o modelo do banco
    novo = CondutorDB(**condutor.model_dump())

    try:
        db.add(novo)  # Adiciona o novo objeto à fila de pendências da sessão atual
        db.commit()  # Efetiva a transação executando o INSERT no MySQL
        db.refresh(
            novo
        )  # Atualiza a instância 'novo' em memória com os dados gerados pelo banco (ex: id)
        return novo  # Retorna o objeto criado (o FastAPI converte automaticamente para CondutorResponse)
    except SQLAlchemyError as err:
        db.rollback()  # Desfaz qualquer alteração pendente na sessão para não corromper a transação
        # Retorna uma mensagem limpa (erro 500) sem vazar detalhes internos do banco para o cliente
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno ao salvar o condutor no banco de dados.",
        ) from err


# READ (ALL): Retorna uma lista contendo todos os condutores cadastrados
@router.get("/", response_model=list[CondutorResponse])
def listar_condutores(db: Session = Depends(get_db)):
    # Busca e retorna todos os registros da tabela de condutores
    return db.query(CondutorDB).all()


# READ (ONE): Busca e retorna um único condutor específico pelo seu ID
@router.get("/{condutor_id}", response_model=CondutorResponse)
def buscar_condutor(condutor_id: int, db: Session = Depends(get_db)):
    # Reutiliza a função auxiliar para buscar o condutor ou disparar erro 404
    return _obter_condutor_ou_404(condutor_id, db)


# UPDATE: Atualiza parcialmente os dados de um condutor existente pelo ID informado
@router.put("/{condutor_id}", response_model=CondutorResponse)
def atualizar_condutor(
    condutor_id: int, dados: CondutorUpdate, db: Session = Depends(get_db)
):
    # Busca o condutor no banco ou dispara erro 404 caso não exista
    condutor = _obter_condutor_ou_404(condutor_id, db)

    # Converte apenas os campos enviados na requisição (exclude_unset=True ignora campos omitidos no JSON)
    dados_atualizados = dados.model_dump(exclude_unset=True)

    # Percorre cada par de chave/valor enviado e atualiza dinamicamente o atributo no objeto do banco
    for campo, valor in dados_atualizados.items():
        setattr(condutor, campo, valor)

    try:
        db.commit()  # Efetiva a transação executando o UPDATE no MySQL
        db.refresh(condutor)  # Recarrega o objeto com os valores atualizados do banco
        return condutor  # Retorna o condutor atualizado
    except SQLAlchemyError as err:
        db.rollback()  # Reverte a transação em caso de falha (ex: tentativa de atualizar para um CPF duplicado)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não foi possível atualizar os dados. Verifique se CPF ou CNH já pertencem a outro condutor.",
        ) from err


# DELETE: Remove um condutor do banco e retorna status HTTP 204 (No Content - resposta vazia)
@router.delete("/{condutor_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_condutor(condutor_id: int, db: Session = Depends(get_db)):
    # Busca o condutor no banco ou dispara erro 404 caso não exista
    condutor = _obter_condutor_ou_404(condutor_id, db)

    try:
        db.delete(condutor)  # Marca o registro encontrado para exclusão na sessão
        db.commit()  # Efetiva a transação executando o DELETE no MySQL
        return  # Retorna vazio conforme exigido pelo padrão HTTP 204
    except SQLAlchemyError as err:
        db.rollback()  # Reverte a exclusão se houver erro (ex: condutor vinculado a uma chave estrangeira)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não foi possível excluir o condutor. Verifique se existem registros vinculados a ele.",
        ) from err
