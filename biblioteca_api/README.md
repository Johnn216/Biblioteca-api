# Biblioteca API

API REST para gerenciamento de uma biblioteca (autores, livros e usuários) com Python, Flask, SQLite e autenticação JWT.

## Estrutura

```
biblioteca_api/
├── app.py              # cria a aplicação, JWT, tratadores de erro e registra os Blueprints
├── database.py         # conexão SQLite, criação das tabelas e admin inicial
├── biblioteca.db       # banco SQLite (criado automaticamente ao iniciar)
├── requirements.txt
├── README.md
├── routes/
│   ├── __init__.py     # registro dos Blueprints
│   ├── autores.py      # CRUD /autores
│   ├── livros.py       # CRUD /livros (JOIN com autores)
│   └── auth.py         # /cadastro, /login, /perfil e controle de perfil
└── testes/
    ├── rodar_cenarios.py  # executa os 16 cenários obrigatórios + extras
    └── evidencias.txt     # saída da última execução
```

## Instalação e execução

```bash
python -m venv venv
# Windows: venv\Scripts\activate   |   Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

A API sobe em `http://127.0.0.1:5000`. Na primeira execução o banco é criado com um administrador:

| E-mail | Senha | Perfil |
|---|---|---|
| admin@biblioteca.com | admin123 | administrador |

Variáveis de ambiente opcionais: `JWT_SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_SENHA`.

## Regras de acesso

- `GET /autores`, `GET /livros` (e por id): públicos.
- `POST`, `PUT`, `DELETE` em autores e livros: exigem token de **administrador**.
- `/cadastro` sempre cria perfil `usuario`.
- `/perfil`: exige qualquer token válido.

Envie o token no header: `Authorization: Bearer <access_token>`.

## Endpoints

| Método | Endpoint | Acesso | Sucesso | Erros |
|---|---|---|---|---|
| POST | /cadastro | público | 201 | 400, 409 |
| POST | /login | público | 200 | 400, 401 |
| GET | /perfil | token | 200 | 401 |
| GET | /autores | público | 200 | |
| GET | /autores/{id} | público | 200 | 404 |
| POST | /autores | admin | 201 | 400, 401, 403 |
| PUT | /autores/{id} | admin | 200 | 400, 401, 403, 404 |
| DELETE | /autores/{id} | admin | 200 | 401, 403, 404, 409 (tem livros) |
| GET | /livros | público | 200 | |
| GET | /livros/{id} | público | 200 | 404 |
| POST | /livros | admin | 201 | 400, 401, 403, 404 (autor) |
| PUT | /livros/{id} | admin | 200 | 400, 401, 403, 404 |
| DELETE | /livros/{id} | admin | 200 | 401, 403, 404 |

Todos os erros retornam JSON no formato `{"erro": "mensagem"}`.

## Roteiro de testes (Postman / Thunder Client)

Faça login como admin primeiro (`POST /login` com o admin acima) e guarde o token como `TOKEN_ADMIN`.

| # | Cenário | Requisição | Corpo | Esperado |
|---|---|---|---|---|
| 1 | Cadastrar autor | POST /autores + TOKEN_ADMIN | `{"nome":"Machado de Assis","nacionalidade":"Brasileira"}` | 201 |
| 2 | Listar autores | GET /autores | | 200 |
| 3 | Autor por id | GET /autores/1 | | 200 |
| 4 | Atualizar autor | PUT /autores/1 + TOKEN_ADMIN | `{"nome":"Joaquim Maria Machado de Assis","nacionalidade":"Brasileira"}` | 200 |
| 5 | Excluir autor | DELETE /autores/2 + TOKEN_ADMIN (autor sem livros) | | 200 |
| 6 | Cadastrar livro | POST /livros + TOKEN_ADMIN | `{"titulo":"Dom Casmurro","ano":1899,"autor_id":1}` | 201 |
| 7 | Livros com autor | GET /livros | | 200, com objeto `autor` |
| 8 | Atualizar livro | PUT /livros/1 + TOKEN_ADMIN | `{"titulo":"Dom Casmurro (ed. revisada)","ano":1900,"autor_id":1}` | 200 |
| 9 | Excluir livro | DELETE /livros/1 + TOKEN_ADMIN | | 200 |
| 10 | Cadastrar usuário | POST /cadastro | `{"nome":"Maria Leitora","email":"maria@email.com","senha":"senha123"}` | 201 |
| 11 | Login | POST /login | `{"email":"maria@email.com","senha":"senha123"}` | 200 + `access_token` (TOKEN_USUARIO) |
| 12 | Perfil com token | GET /perfil + TOKEN_USUARIO | | 200 |
| 13 | Perfil sem token | GET /perfil | | 401 |
| 14 | Livro como usuário comum | POST /livros + TOKEN_USUARIO | `{"titulo":"Memórias Póstumas","ano":1881,"autor_id":1}` | 403 |
| 15 | Livro como admin | POST /livros + TOKEN_ADMIN | `{"titulo":"Memórias Póstumas de Brás Cubas","ano":1881,"autor_id":1}` | 201 |
| 16 | Registro inexistente | GET /livros/9999 | | 404 |

## Testes automatizados

```bash
python testes/rodar_cenarios.py
```

Roda os 16 cenários acima e mais 8 casos de erro num banco temporário (não altera `biblioteca.db`). A saída da última execução está em `testes/evidencias.txt`: 24/24 com o status esperado.
