# API REST — Gerenciamento de Biblioteca

> Desenvolvido por: **Fellipe de Castro Oliveira**

API REST desenvolvida com **Python**, **Flask**, **SQLite** e **JWT** (`Flask-JWT-Extended`) para gerenciamento de autores, livros e autenticação de usuários com controle de perfil (`usuario` e `administrador`), seguindo modularização com **Blueprints**, validação de dados, consultas com `INNER JOIN` e tratamento padronizado de erros HTTP.

---

## Estrutura do Projeto

```text
biblioteca_api/
├── app.py
├── database.py
├── biblioteca.db
├── requirements.txt
├── README.md
├── routes/
│   ├── __init__.py
│   ├── autores.py
│   ├── livros.py
│   └── auth.py
└── evidencias/
    ├── resumo.txt
    ├── evidencias.txt
    └── teste-01.png ... teste-16.png
```

---

## Banco de Dados (SQLite)

- **autores**: `id` (INTEGER PRIMARY KEY), `nome` (TEXT NOT NULL), `nacionalidade` (TEXT)
- **livros**: `id` (INTEGER PRIMARY KEY), `titulo` (TEXT NOT NULL), `ano` (INTEGER), `autor_id` (INTEGER FOREIGN KEY → `autores.id`)
- **usuarios**: `id` (INTEGER PRIMARY KEY), `nome` (TEXT NOT NULL), `email` (TEXT UNIQUE NOT NULL), `senha` (TEXT NOT NULL com `generate_password_hash()`), `perfil` (`usuario` ou `administrador`)

---

## Instalação e Execução

1. Clone o repositório e acesse a pasta do projeto:
   ```bash
   git clone https://github.com/fellipedecastro0/biblioteca_api.git
   cd biblioteca_api
   ```

2. (Opcional) Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   # Windows (PowerShell):
   .\venv\Scripts\Activate.ps1
   # Linux/Mac:
   source venv/bin/activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

4. Execute a aplicação:
   ```bash
   python app.py
   ```
   A API ficará disponível em `http://127.0.0.1:5000` e o banco `biblioteca.db` é inicializado automaticamente ao iniciar o servidor.

---

## Endpoints

### Autores (`/autores`)
| Método | Endpoint | Funcionalidade | Autenticação |
| --- | --- | --- | --- |
| `GET` | `/autores` | Listar todos os autores | Pública |
| `GET` | `/autores/<id>` | Consultar autor específico | Pública |
| `POST` | `/autores` | Cadastrar autor | Pública |
| `PUT` | `/autores/<id>` | Atualizar autor | Pública |
| `DELETE` | `/autores/<id>` | Excluir autor | Pública |

### Livros (`/livros`)
| Método | Endpoint | Funcionalidade | Autenticação |
| --- | --- | --- | --- |
| `GET` | `/livros` | Listar todos os livros com autor (`INNER JOIN`) | Pública |
| `GET` | `/livros/<id>` | Consultar livro específico com autor (`INNER JOIN`) | Pública |
| `POST` | `/livros` | Cadastrar livro | JWT (`administrador`) |
| `PUT` | `/livros/<id>` | Atualizar livro | JWT (`administrador`) |
| `DELETE` | `/livros/<id>` | Excluir livro | JWT (`administrador`) |

### Autenticação (`/cadastro`, `/login`, `/perfil`)
| Método | Endpoint | Funcionalidade | Autenticação |
| --- | --- | --- | --- |
| `POST` | `/cadastro` | Cadastrar usuário (`usuario` ou `administrador`) | Pública |
| `POST` | `/login` | Realizar login e obter token JWT | Pública |
| `GET` | `/perfil` | Consultar perfil autenticado | JWT |

---

## Evidências dos Testes Realizados

Os 16 cenários obrigatórios (casos de sucesso e erro) foram executados e documentados na pasta [`evidencias/`](evidencias/), incluindo os logs completos em [`evidencias/evidencias.txt`](evidencias/evidencias.txt) e o resumo em [`evidencias/resumo.txt`](evidencias/resumo.txt).

| # | Cenário | Método / Rota | Status | Evidência |
| --- | --- | --- | --- | --- |
| 1 | Cadastrar um autor | `POST /autores` | `201` | [teste-01.png](evidencias/teste-01.png) |
| 2 | Consultar todos os autores | `GET /autores` | `200` | [teste-02.png](evidencias/teste-02.png) |
| 3 | Consultar autor pelo identificador | `GET /autores/1` | `200` | [teste-03.png](evidencias/teste-03.png) |
| 4 | Atualizar um autor | `PUT /autores/1` | `200` | [teste-04.png](evidencias/teste-04.png) |
| 5 | Excluir um autor | `DELETE /autores/2` | `200` | [teste-05.png](evidencias/teste-05.png) |
| 6 | Cadastrar livro relacionado a um autor | `POST /livros` | `201` | [teste-06.png](evidencias/teste-06.png) |
| 7 | Consultar livros com informações dos autores (`JOIN`) | `GET /livros` | `200` | [teste-07.png](evidencias/teste-07.png) |
| 8 | Atualizar um livro | `PUT /livros/1` | `200` | [teste-08.png](evidencias/teste-08.png) |
| 9 | Excluir um livro | `DELETE /livros/1` | `200` | [teste-09.png](evidencias/teste-09.png) |
| 10 | Cadastrar um usuário | `POST /cadastro` | `201` | [teste-10.png](evidencias/teste-10.png) |
| 11 | Realizar login e obter o JWT | `POST /login` | `200` | [teste-11.png](evidencias/teste-11.png) |
| 12 | Acessar `/perfil` com token válido | `GET /perfil` | `200` | [teste-12.png](evidencias/teste-12.png) |
| 13 | Tentar acessar `/perfil` sem token | `GET /perfil` | `401` | [teste-13.png](evidencias/teste-13.png) |
| 14 | Tentar cadastrar livro como usuário comum | `POST /livros` | `403` | [teste-14.png](evidencias/teste-14.png) |
| 15 | Cadastrar livro como administrador | `POST /livros` | `201` | [teste-15.png](evidencias/teste-15.png) |
| 16 | Tentar consultar registro inexistente | `GET /livros/9999` | `404` | [teste-16.png](evidencias/teste-16.png) |

### Capturas de Tela dos 16 Testes

#### 1. Cadastrar um autor (`POST /autores` → `201`)
![Teste 01](evidencias/teste-01.png)

#### 2. Consultar todos os autores (`GET /autores` → `200`)
![Teste 02](evidencias/teste-02.png)

#### 3. Consultar autor pelo identificador (`GET /autores/1` → `200`)
![Teste 03](evidencias/teste-03.png)

#### 4. Atualizar um autor (`PUT /autores/1` → `200`)
![Teste 04](evidencias/teste-04.png)

#### 5. Excluir um autor (`DELETE /autores/2` → `200`)
![Teste 05](evidencias/teste-05.png)

#### 6. Cadastrar livro relacionado a um autor (`POST /livros` → `201`)
![Teste 06](evidencias/teste-06.png)

#### 7. Consultar livros com informações dos autores (`GET /livros` → `200`)
![Teste 07](evidencias/teste-07.png)

#### 8. Atualizar um livro (`PUT /livros/1` → `200`)
![Teste 08](evidencias/teste-08.png)

#### 9. Excluir um livro (`DELETE /livros/1` → `200`)
![Teste 09](evidencias/teste-09.png)

#### 10. Cadastrar um usuário (`POST /cadastro` → `201`)
![Teste 10](evidencias/teste-10.png)

#### 11. Realizar login e obter o JWT (`POST /login` → `200`)
![Teste 11](evidencias/teste-11.png)

#### 12. Acessar `/perfil` com token válido (`GET /perfil` → `200`)
![Teste 12](evidencias/teste-12.png)

#### 13. Tentar acessar `/perfil` sem token (`GET /perfil` → `401`)
![Teste 13](evidencias/teste-13.png)

#### 14. Tentar cadastrar livro como usuário comum (`POST /livros` → `403`)
![Teste 14](evidencias/teste-14.png)

#### 15. Cadastrar livro como administrador (`POST /livros` → `201`)
![Teste 15](evidencias/teste-15.png)

#### 16. Tentar consultar registro inexistente (`GET /livros/9999` → `404`)
![Teste 16](evidencias/teste-16.png)
