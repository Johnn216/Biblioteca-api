from .auth import auth_bp
from .autores import autores_bp
from .livros import livros_bp


def registrar_blueprints(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)



#Jhonathan Magalhães
