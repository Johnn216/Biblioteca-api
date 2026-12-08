import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_erro=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


SCHEMA = """
CREATE TABLE IF NOT EXISTS autores (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    nome          TEXT    NOT NULL,
    nacionalidade TEXT
);

CREATE TABLE IF NOT EXISTS livros (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo   TEXT    NOT NULL,
    ano      INTEGER,
    autor_id INTEGER NOT NULL,
    FOREIGN KEY (autor_id) REFERENCES autores (id)
);

CREATE TABLE IF NOT EXISTS usuarios (
    id     INTEGER PRIMARY KEY AUTOINCREMENT,
    nome   TEXT NOT NULL,
    email  TEXT UNIQUE NOT NULL,
    senha  TEXT NOT NULL,
    perfil TEXT NOT NULL DEFAULT 'usuario'
           CHECK (perfil IN ('usuario', 'administrador'))
);
"""


def init_db(app):
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        email = app.config["ADMIN_EMAIL"]
        existe = db.execute("SELECT 1 FROM usuarios WHERE email = ?", (email,)).fetchone()
        if not existe:
            db.execute(
                "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, 'administrador')",
                ("Administrador", email, generate_password_hash(app.config["ADMIN_SENHA"])),
            )
        db.commit()
    app.teardown_appcontext(close_db)


#Jhonathan Magalhães
