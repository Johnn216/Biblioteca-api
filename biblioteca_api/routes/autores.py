import sqlite3

from flask import Blueprint, jsonify, request

from database import get_db
from .auth import admin_required

autores_bp = Blueprint("autores", __name__, url_prefix="/autores")


def buscar_autor(autor_id):
    return get_db().execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()


@autores_bp.get("")
def listar():
    linhas = get_db().execute("SELECT * FROM autores ORDER BY id").fetchall()
    return jsonify([dict(l) for l in linhas]), 200


@autores_bp.get("/<int:autor_id>")
def consultar(autor_id):
    autor = buscar_autor(autor_id)
    if autor is None:
        return jsonify(erro="Autor não encontrado."), 404
    return jsonify(dict(autor)), 200


@autores_bp.post("")
@admin_required
def cadastrar():
    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    if not nome:
        return jsonify(erro="Campo obrigatório: nome."), 400

    db = get_db()
    cur = db.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (nome, dados.get("nacionalidade")),
    )
    db.commit()
    return jsonify(dict(buscar_autor(cur.lastrowid))), 201


@autores_bp.put("/<int:autor_id>")
@admin_required
def atualizar(autor_id):
    if buscar_autor(autor_id) is None:
        return jsonify(erro="Autor não encontrado."), 404

    dados = request.get_json(silent=True) or {}
    nome = (dados.get("nome") or "").strip()
    if not nome:
        return jsonify(erro="Campo obrigatório: nome."), 400

    db = get_db()
    db.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, dados.get("nacionalidade"), autor_id),
    )
    db.commit()
    return jsonify(dict(buscar_autor(autor_id))), 200


@autores_bp.delete("/<int:autor_id>")
@admin_required
def excluir(autor_id):
    if buscar_autor(autor_id) is None:
        return jsonify(erro="Autor não encontrado."), 404

    db = get_db()
    try:
        db.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(erro="Autor possui livros cadastrados; exclua os livros antes."), 409
    return jsonify(mensagem="Autor excluído com sucesso."), 200


#Jhonathan Magalhães
