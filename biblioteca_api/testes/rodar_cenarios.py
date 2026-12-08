import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app

db_path = os.path.join(tempfile.mkdtemp(), "teste.db")
app = create_app({"DATABASE": db_path, "TESTING": True})
c = app.test_client()
resultados = []


def cenario(n, titulo, metodo, url, esperado, corpo=None, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    r = getattr(c, metodo)(url, json=corpo, headers=headers)
    ok = r.status_code == esperado
    resultados.append(ok)
    print(f"[{'OK ' if ok else 'FALHOU'}] {n:>2}. {titulo}")
    print(f"      {metodo.upper()} {url}  ->  {r.status_code} (esperado {esperado})")
    if corpo is not None:
        print(f"      corpo enviado: {json.dumps(corpo, ensure_ascii=False)}")
    print(f"      resposta: {json.dumps(r.get_json(), ensure_ascii=False)[:300]}\n")
    return r.get_json()


admin = c.post("/login", json={"email": "admin@biblioteca.com", "senha": "admin123"}).get_json()["access_token"]

a = cenario(1, "Cadastrar um autor", "post", "/autores", 201, {"nome": "Machado de Assis", "nacionalidade": "Brasileira"}, admin)
cenario(2, "Consultar todos os autores", "get", "/autores", 200)
cenario(3, "Consultar autor pelo id", "get", f"/autores/{a['id']}", 200)
cenario(4, "Atualizar um autor", "put", f"/autores/{a['id']}", 200, {"nome": "Joaquim Maria Machado de Assis", "nacionalidade": "Brasileira"}, admin)
tmp = c.post("/autores", json={"nome": "Autor Temporário"}, headers={"Authorization": f"Bearer {admin}"}).get_json()
cenario(5, "Excluir um autor", "delete", f"/autores/{tmp['id']}", 200, token=admin)
l = cenario(6, "Cadastrar livro relacionado a um autor", "post", "/livros", 201, {"titulo": "Dom Casmurro", "ano": 1899, "autor_id": a["id"]}, admin)
cenario(7, "Consultar livros com dados dos autores (JOIN)", "get", "/livros", 200)
cenario(8, "Atualizar um livro", "put", f"/livros/{l['id']}", 200, {"titulo": "Dom Casmurro (ed. revisada)", "ano": 1900, "autor_id": a["id"]}, admin)
cenario(9, "Excluir um livro", "delete", f"/livros/{l['id']}", 200, token=admin)
cenario(10, "Cadastrar um usuário", "post", "/cadastro", 201, {"nome": "Maria Leitora", "email": "maria@email.com", "senha": "senha123"})
login = cenario(11, "Login e obtenção do JWT", "post", "/login", 200, {"email": "maria@email.com", "senha": "senha123"})
comum = login["access_token"]
cenario(12, "Acessar /perfil com token válido", "get", "/perfil", 200, token=comum)
cenario(13, "Acessar /perfil sem token", "get", "/perfil", 401)
cenario(14, "Cadastrar livro como usuário comum", "post", "/livros", 403, {"titulo": "Memórias Póstumas", "ano": 1881, "autor_id": a["id"]}, comum)
cenario(15, "Cadastrar livro como administrador", "post", "/livros", 201, {"titulo": "Memórias Póstumas de Brás Cubas", "ano": 1881, "autor_id": a["id"]}, admin)
cenario(16, "Consultar registro inexistente", "get", "/livros/9999", 404)

print("--- extras de erro ---\n")
cenario("E1", "Cadastrar autor sem nome", "post", "/autores", 400, {"nacionalidade": "X"}, admin)
cenario("E2", "Livro com autor inexistente", "post", "/livros", 404, {"titulo": "Fantasma", "autor_id": 999}, admin)
cenario("E3", "E-mail duplicado no cadastro", "post", "/cadastro", 409, {"nome": "Maria", "email": "maria@email.com", "senha": "x"})
cenario("E4", "Login com senha errada", "post", "/login", 401, {"email": "maria@email.com", "senha": "errada"})
cenario("E5", "Token inválido", "get", "/perfil", 401, token="abc.def.ghi")
cenario("E6", "Excluir autor que ainda tem livros", "delete", f"/autores/{a['id']}", 409, token=admin)
cenario("E7", "Atualizar autor inexistente", "put", "/autores/9999", 404, {"nome": "Ninguém"}, admin)
cenario("E8", "Rota inexistente", "get", "/nao-existe", 404)

print(f"RESULTADO: {sum(resultados)}/{len(resultados)} cenários com o status esperado")
sys.exit(0 if all(resultados) else 1)
