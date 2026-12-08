# 📚 Biblioteca API

API REST para gerenciar uma biblioteca: CRUD de autores e livros, com autenticação JWT e controle de acesso por perfil (`usuario` e `administrador`).

Feita com **Python, Flask, Flask-JWT-Extended e SQLite**, organizada em Blueprints (`routes/autores.py`, `routes/livros.py`, `routes/auth.py`).

## Como rodar

```bash
python -m venv venv
venv\Scripts\activate        # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

A API sobe em `http://127.0.0.1:5000`. O banco `biblioteca.db` é criado sozinho, com um administrador padrão: `admin@biblioteca.com` / `admin123`.

## Como funciona

- `POST /cadastro` cria um usuário comum (a senha é salva com `generate_password_hash`).
- `POST /login` devolve um JWT, que vai no header `Authorization: Bearer <token>`.
- `GET /perfil` mostra os dados do usuário logado.
- `GET /autores` e `GET /livros` (e por id) são públicos. Os livros vêm com os dados do autor, via JOIN.
- `POST`, `PUT` e `DELETE` em `/autores` e `/livros` são só para administrador.
- Os erros voltam em JSON, `{"erro": "..."}`, com o código certo: 400, 401, 403, 404 ou 409.

## Testes realizados

Feitos no Postman / Thunder Client. Os prints estão em [`testes/prints`](testes/prints).

| # | Cenário | Resultado |
|---|---|---|
| 1 | Cadastrar autor | ✅ 201 |
| 2 | Listar autores | ✅ 200 |
| 3 | Consultar autor por id | ✅ 200 |
| 4 | Atualizar autor | ✅ 200 |
| 5 | Excluir autor | ✅ 200 |
| 6 | Cadastrar livro com autor | ✅ 201 |
| 7 | Listar livros com dados do autor | ✅ 200 |
| 8 | Atualizar livro | ✅ 200 |
| 9 | Excluir livro | ✅ 200 |
| 10 | Cadastrar usuário | ✅ 201 |
| 11 | Login e obtenção do JWT | ✅ 200 |
| 12 | `/perfil` com token | ✅ 200 |
| 13 | `/perfil` sem token | ✅ 401 |
| 14 | Cadastrar livro como usuário comum | ✅ 403 |
| 15 | Cadastrar livro como administrador | ✅ 201 |
| 16 | Consultar registro inexistente | ✅ 404 |

Teste automatizado: `python testes/rodar_cenarios.py`, que dá 24/24 cenários OK.

---
Autor: **Jhonathan Magalhães da Cruz**
