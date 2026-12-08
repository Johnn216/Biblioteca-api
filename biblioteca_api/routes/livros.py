from flask import Blueprint, jsonify, request

from database import get_db
from .auth import admin_required

livros_bp = Blueprint("livros", __name__, url_prefix="/livros")

SELECT_LIVRO_COM_AUTOR = """
    SELECT l.id, l.titulo, l.ano,
           a.id AS autor_id, a.nome AS autor_nome, a.nacionalidade AS autor_nacionalidade
    FROM livros l
    JOIN autores a ON a.id = l.autor_id
"""


def para_json(linha):
    return {
        "id": linha["id"],
        "titulo": linha["titulo"],
        "ano": linha["ano"],
        "autor": {
            "id": linha["autor_id"],
            "nome": linha["autor_nome"],
            "nacionalidade": linha["autor_nacionalidade"],
        },
    }


def buscar_livro(livro_id):
    return get_db().execute(SELECT_LIVRO_COM_AUTOR + " WHERE l.id = ?", (livro_id,)).fetchone()


def validar(dados):
    titulo = (dados.get("titulo") or "").strip()
    autor_id = dados.get("autor_id")
    ano = dados.get("ano")

    if not titulo or autor_id is None:
        return "Campos obrigatórios: titulo, autor_id.", 400
    if not isinstance(autor_id, int) or (ano is not None and not isinstance(ano, int)):
        return "autor_id e ano devem ser números inteiros.", 400
    if get_db().execute("SELECT 1 FROM autores WHERE id = ?", (autor_id,)).fetchone() is None:
        return "Autor informado não existe.", 404
    return None, None


@livros_bp.get("")
def listar():
    linhas = get_db().execute(SELECT_LIVRO_COM_AUTOR + " ORDER BY l.id").fetchall()
    return jsonify([para_json(l) for l in linhas]), 200


@livros_bp.get("/<int:livro_id>")
def consultar(livro_id):
    livro = buscar_livro(livro_id)
    if livro is None:
        return jsonify(erro="Livro não encontrado."), 404
    return jsonify(para_json(livro)), 200


@livros_bp.post("")
@admin_required
def cadastrar():
    dados = request.get_json(silent=True) or {}
    erro, status = validar(dados)
    if erro:
        return jsonify(erro=erro), status

    db = get_db()
    cur = db.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (dados["titulo"].strip(), dados.get("ano"), dados["autor_id"]),
    )
    db.commit()
    return jsonify(para_json(buscar_livro(cur.lastrowid))), 201


@livros_bp.put("/<int:livro_id>")
@admin_required
def atualizar(livro_id):
    if buscar_livro(livro_id) is None:
        return jsonify(erro="Livro não encontrado."), 404

    dados = request.get_json(silent=True) or {}
    erro, status = validar(dados)
    if erro:
        return jsonify(erro=erro), status

    db = get_db()
    db.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (dados["titulo"].strip(), dados.get("ano"), dados["autor_id"], livro_id),
    )
    db.commit()
    return jsonify(para_json(buscar_livro(livro_id))), 200


@livros_bp.delete("/<int:livro_id>")
@admin_required
def excluir(livro_id):
    if buscar_livro(livro_id) is None:
        return jsonify(erro="Livro não encontrado."), 404
    db = get_db()
    db.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    db.commit()
    return jsonify(mensagem="Livro excluído com sucesso."), 200

#Jhonathan Magalhães
