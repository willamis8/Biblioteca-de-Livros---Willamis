from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from enum import IntEnum

app = FastAPI(
    title="Sistema de Biblioteca",
    description="API simples para gerenciamento de livros",
)

banco_livros = []
contador_id = 1


class Categoria(IntEnum):
    ROMANCE = 1
    ACAO = 2
    FICCAO = 3
    COMEDIA = 4
    SUSPENSE = 5
    TERROR = 6
    OUTROS = 99


class Status(IntEnum):
    ATIVO = 1
    INATIVO = 2
    REMOVIDO = 9


class NovoLivro(BaseModel):
    titulo: str
    autor: str
    editora: str
    categoria: Categoria
    ano: int


class AlterarStatus(BaseModel):
    novo_status: Status


class Livro(BaseModel):
    id: int
    titulo: str
    autor: str
    editora: str
    categoria: Categoria
    ano: int
    disponivel: bool
    status: Status


@app.post("/livros/", response_model=dict)
def cadastrar_livro(livro: NovoLivro):
    global contador_id
    novo = Livro(
        id=contador_id,
        titulo=livro.titulo,
        autor=livro.autor,
        editora=livro.editora,
        categoria=livro.categoria,
        ano=livro.ano,
        disponivel=True,
        status=Status.ATIVO,
    )
    banco_livros.append(novo)
    contador_id += 1
    return {"mensagem": "Livro cadastrado", "id": novo.id}


@app.get("/livros/", response_model=List[Livro])
def listar_livros():
    return [livro for livro in banco_livros if livro.status != Status.REMOVIDO]


@app.get("/livros/pesquisa/", response_model=List[Livro])
def buscar_livros(consulta: str):
    resultado = []
    for livro in banco_livros:
        if livro.status == Status.REMOVIDO:
            continue
        if consulta.lower() in livro.titulo.lower() or \
           consulta.lower() in livro.autor.lower() or \
           consulta.lower() in livro.editora.lower():
            resultado.append(livro)
    return resultado


@app.patch("/livros/{id_livro}/status/", response_model=dict)
def alterar_status(id_livro: int, dados: AlterarStatus):
    for livro in banco_livros:
        if livro.id == id_livro:
            livro.status = dados.novo_status
            return {"mensagem": "Status atualizado"}
    raise HTTPException(status_code=404, detail="Livro nao encontrado")


@app.delete("/livros/{id_livro}/", response_model=dict)
def remover_livro(id_livro: int):
    for livro in banco_livros:
        if livro.id == id_livro:
            livro.status = Status.REMOVIDO
            return {"mensagem": "Livro removido"}
    raise HTTPException(status_code=404, detail="Livro nao encontrado")


@app.get("/", include_in_schema=False)
def home():
    return {
        "titulo": "API de Biblioteca Simples",
        "endpoints": {
            "cadastrar": "POST /livros/",
            "listar": "GET /livros/",
            "buscar": "GET /livros/pesquisa/?consulta=...",
            "alterar status": "PATCH /livros/{id}/status/",
            "remover": "DELETE /livros/{id}/"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
