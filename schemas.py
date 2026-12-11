from pydantic import BaseModel, Field

# Schema usado para validar os dados enviados pelo cliente ao CADASTRAR (POST) um condutor
class CondutorCreate(BaseModel):
    nome: str = Field(..., min_length=3, json_schema_extra={"example": "João da Silva"})
    cpf: str = Field(..., min_length=11, max_length=14, json_schema_extra={"example": "123.456.789-00"})
    cnh: str = Field(..., min_length=9, max_length=11, json_schema_extra={"example": "12345678900"})
    categoria_cnh: str = Field(..., max_length=5, json_schema_extra={"example": "AB"})
    ativo: bool = True

# Schema usado para ATUALIZAR (PUT) um condutor; todos os campos são opcionais (None)
class CondutorUpdate(BaseModel):
    nome: str | None = None
    categoria_cnh: str | None = None
    ativo: bool | None = None

# Schema usado para formatar a RESPOSTA enviada pela API (herda os campos de CondutorCreate + o 'id')
class CondutorResponse(CondutorCreate):
    id: int

    class Config:
        # Permite que o Pydantic leia os dados diretamente de um objeto/modelo do SQLAlchemy
        from_attributes = True
