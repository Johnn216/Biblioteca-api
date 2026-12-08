import os

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from werkzeug.exceptions import HTTPException

from database import init_db
from routes import registrar_blueprints


def create_app(config_extra=None):
    app = Flask(__name__)
    base = os.path.dirname(os.path.abspath(__file__))

    app.config.update(
        DATABASE=os.path.join(base, "biblioteca.db"),
        JWT_SECRET_KEY=os.environ.get("JWT_SECRET_KEY", "troque-esta-chave-em-producao-32-bytes-ou-mais"),
        ADMIN_EMAIL=os.environ.get("ADMIN_EMAIL", "admin@biblioteca.com"),
        ADMIN_SENHA=os.environ.get("ADMIN_SENHA", "admin123"),
    )
    if config_extra:
        app.config.update(config_extra)

    app.json.sort_keys = False

    jwt = JWTManager(app)
    registrar_erros_jwt(jwt)
    registrar_erros_http(app)

    init_db(app)
    registrar_blueprints(app)
    return app


def registrar_erros_jwt(jwt):
    @jwt.unauthorized_loader
    def sem_token(motivo):
        return jsonify(erro="Token ausente. Envie 'Authorization: Bearer <token>'."), 401

    @jwt.invalid_token_loader
    def token_invalido(motivo):
        return jsonify(erro="Token inválido."), 401

    @jwt.expired_token_loader
    def token_expirado(header, payload):
        return jsonify(erro="Token expirado. Faça login novamente."), 401


def registrar_erros_http(app):
    @app.errorhandler(HTTPException)
    def erro_http(e):
        return jsonify(erro=e.description), e.code

    @app.errorhandler(Exception)
    def erro_interno(e):
        app.logger.exception(e)
        return jsonify(erro="Erro interno do servidor."), 500


if __name__ == "__main__":
    create_app().run(debug=True)


#Jhonathan Magalhães
