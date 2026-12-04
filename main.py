import logging
from fastapi import FastAPI, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from mysql.connector import Error as MySQLError
from pydantic import BaseModel, Field
from database import executar_sql

app = FastAPI(title="API Clínica Pet — Tutores e Pets")

@app.exception_handler(MySQLError)
def erro_de_banco(_request: Request, exc: MySQLError):
    logging.getLogger("uvicorn.error").error("Erro no MySQL: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Não foi possível acessar o banco de dados."},
    )

class TutorCreate(BaseModel):
    nome: str = Field(..., min_length=1, max_length=100)
    telefone: str = Field(..., min_length=1, max_length=20)
    email: str = Field(..., min_length=1, max_length=100)

class PetCreate(BaseModel):
    nome: str = Field(..., min_length=1, max_length=100)
    especie: str = Field(..., min_length=1, max_length=50)
    raca: str | None = Field(default=None, max_length=50)
    idade: int | None = Field(default=None, ge=0)
    tutor_id: int = Field(..., gt=0)

@app.get("/tutores")
def listartutores():
    return {"dados": executar_sql("SELECT id, nome, telefone, email FROM tutores ORDER BY id")}

@app.get("/tutores/{tutor_id}")
def consultartutor(tutor_id: int = Path(gt=0)):
    resultado = executar_sql("SELECT id, nome, telefone, email FROM tutores WHERE id = %s", (tutor_id,))
    if not resultado:
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    return {"dados": resultado[0]}

@app.post("/tutores", status_code=201)
def criartutor(tutor: TutorCreate):
    novo_id = executar_sql(
        "INSERT INTO tutores (nome, telefone, email) VALUES (%s, %s, %s)",
        (tutor.nome, tutor.telefone, tutor.email),
    )
    return {"mensagem": "Tutor cadastrado com sucesso", "id": novo_id}

@app.put("/tutores/{tutor_id}")
def atualizatutor(tutor_id: int = Path(gt=0), tutor: TutorCreate = ...):
    if not executar_sql("SELECT id FROM tutores WHERE id = %s", (tutor_id,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    executar_sql(
        "UPDATE tutores SET nome = %s, telefone = %s, email = %s WHERE id = %s",
        (tutor.nome, tutor.telefone, tutor.email, tutor_id),
    )
    return {"mensagem": "Tutor atualizado com sucesso"}

@app.delete("/tutores/{tutor_id}")
def excluitutor(tutor_id: int = Path(gt=0)):
    if not executar_sql("SELECT id FROM tutores WHERE id = %s", (tutor_id,)):
        raise HTTPException(status_code=404, detail="Tutor não encontrado")
    executar_sql("DELETE FROM tutores WHERE id = %s", (tutor_id,))
    return {"mensagem": "Tutor excluído com sucesso"}

@app.get("/pets")
def listarpets():
    return {"dados": executar_sql("SELECT id, nome, especie, raca, idade, tutor_id FROM pets ORDER BY id")}

@app.get("/pets/{pet_id}")
def consultarpet(pet_id: int = Path(gt=0)):
    resultado = executar_sql("SELECT id, nome, especie, raca, idade, tutor_id FROM pets WHERE id = %s", (pet_id,))
    if not resultado:
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    return {"dados": resultado[0]}

@app.post("/pets", status_code=201)
def criarpet(pet: PetCreate):
    if not executar_sql("SELECT id FROM tutores WHERE id = %s", (pet.tutor_id,)):
        raise HTTPException(status_code=400, detail="Tutor informado não existe")
    novo_id = executar_sql(
        "INSERT INTO pets (nome, especie, raca, idade, tutor_id) VALUES (%s, %s, %s, %s, %s)",
        (pet.nome, pet.especie, pet.raca, pet.idade, pet.tutor_id),
    )
    return {"mensagem": "Pet cadastrado com sucesso", "id": novo_id}

@app.put("/pets/{pet_id}")
def atualizapet(pet_id: int = Path(gt=0), pet: PetCreate = ...):
    if not executar_sql("SELECT id FROM pets WHERE id = %s", (pet_id,)):
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    if not executar_sql("SELECT id FROM tutores WHERE id = %s", (pet.tutor_id,)):
        raise HTTPException(status_code=400, detail="Tutor informado não existe")
    executar_sql(
        "UPDATE pets SET nome = %s, especie = %s, raca = %s, idade = %s, tutor_id = %s WHERE id = %s",
        (pet.nome, pet.especie, pet.raca, pet.idade, pet.tutor_id, pet_id),
    )
    return {"mensagem": "Pet atualizado com sucesso"}

@app.delete("/pets/{pet_id}")
def excluipet(pet_id: int = Path(gt=0)):
    if not executar_sql("SELECT id FROM pets WHERE id = %s", (pet_id,)):
        raise HTTPException(status_code=404, detail="Pet não encontrado")
    executar_sql("DELETE FROM pets WHERE id = %s", (pet_id,))
    return {"mensagem": "Pet excluído com sucesso"}