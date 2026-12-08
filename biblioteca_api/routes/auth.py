import sqlite3
from functools import wraps

from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_db

auth_bp = Blueprint("auth", __name__)


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        if get_jwt().get("perfil") != "administrador":
            return jsonify(erro="Acesso negado: apenas administradores."), 403
        return fn(*args, **kwargs)
    return wrapper


@auth_bp.post("/cadastro")
def cadastro():
    dados = request.get_json(silent=True) or {}
    nome, email, senha = dados.get("nome"), dados.get("email"), dados.get("senha")

    if not nome or not email or not senha:
        return jsonify(erro="Campos obrigatórios: nome, email, senha."), 400

    senha_hash = generate_password_hash(senha)
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, 'usuario')",
            (nome, email, senha_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(erro="E-mail já cadastrado."), 409

    return jsonify(id=cur.lastrowid, nome=nome, email=email, perfil="usuario"), 201


@auth_bp.post("/login")
def login():
    dados = request.get_json(silent=True) or {}
    email, senha = dados.get("email"), dados.get("senha")
    if not email or not senha:
        return jsonify(erro="Campos obrigatórios: email, senha."), 400

    usuario = get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()

    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify(erro="E-mail ou senha inválidos."), 401

    token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={"perfil": usuario["perfil"]},
    )
    return jsonify(access_token=token), 200


@auth_bp.get("/perfil")
@jwt_required()
def perfil():
    usuario_id = get_jwt_identity()
    usuario = get_db().execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?", (usuario_id,)
    ).fetchone()
    if usuario is None:
        return jsonify(erro="Usuário não encontrado."), 404
    return jsonify(dict(usuario)), 200



#Jhonathan Magalhães
