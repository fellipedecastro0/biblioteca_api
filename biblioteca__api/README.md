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
└── routes/
    ├── __init__.py
    ├── autores.py
    ├── livros.py
    └── auth.py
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

Todos os 16 cenários obrigatórios (casos de sucesso e erro) foram executados e validados. Abaixo estão as requisições e respostas obtidas:

### 1. Cadastrar autor (`POST /autores`) — `201 Created`
**Requisição:**
```json
{
  "nome": "Machado de Assis",
  "nacionalidade": "Brasileira"
}
```
**Resposta (`201`):**
```json
{
  "autor": {
    "id": 1,
    "nacionalidade": "Brasileira",
    "nome": "Machado de Assis"
  },
  "mensagem": "Autor cadastrado com sucesso."
}
```

### 2. Consultar todos os autores (`GET /autores`) — `200 OK`
**Resposta (`200`):**
```json
{
  "autores": [
    {
      "id": 1,
      "nacionalidade": "Brasileira",
      "nome": "Machado de Assis"
    },
    {
      "id": 2,
      "nacionalidade": "Brasileira",
      "nome": "Clarice Lispector"
    }
  ],
  "total": 2
}
```

### 3. Consultar um autor pelo identificador (`GET /autores/1`) — `200 OK`
**Resposta (`200`):**
```json
{
  "id": 1,
  "nacionalidade": "Brasileira",
  "nome": "Machado de Assis"
}
```

### 4. Atualizar um autor (`PUT /autores/1`) — `200 OK`
**Requisição:**
```json
{
  "nome": "Joaquim Maria Machado de Assis",
  "nacionalidade": "Brasileira"
}
```
**Resposta (`200`):**
```json
{
  "autor": {
    "id": 1,
    "nacionalidade": "Brasileira",
    "nome": "Joaquim Maria Machado de Assis"
  },
  "mensagem": "Autor atualizado com sucesso."
}
```

### 5. Excluir um autor (`DELETE /autores/2`) — `200 OK`
**Resposta (`200`):**
```json
{
  "mensagem": "Autor excluído com sucesso."
}
```

### 6 e 15. Cadastrar um livro relacionado a um autor como administrador (`POST /livros`) — `201 Created`
**Header:** `Authorization: Bearer <token_administrador>`
**Requisição:**
```json
{
  "titulo": "Dom Casmurro",
  "ano": 1899,
  "autor_id": 1
}
```
**Resposta (`201`):**
```json
{
  "livro": {
    "ano": 1899,
    "autor": {
      "id": 1,
      "nacionalidade": "Brasileira",
      "nome": "Joaquim Maria Machado de Assis"
    },
    "autor_id": 1,
    "id": 1,
    "titulo": "Dom Casmurro"
  },
  "mensagem": "Livro cadastrado com sucesso."
}
```

### 7. Consultar livros com informações dos autores via `JOIN` (`GET /livros`) — `200 OK`
**Resposta (`200`):**
```json
{
  "livros": [
    {
      "ano": 1899,
      "autor": {
        "id": 1,
        "nacionalidade": "Brasileira",
        "nome": "Joaquim Maria Machado de Assis"
      },
      "autor_id": 1,
      "id": 1,
      "titulo": "Dom Casmurro"
    }
  ],
  "total": 1
}
```

### 8. Atualizar um livro (`PUT /livros/1`) — `200 OK`
**Header:** `Authorization: Bearer <token_administrador>`
**Requisição:**
```json
{
  "titulo": "Dom Casmurro (Edição Revisada)",
  "ano": 1900,
  "autor_id": 1
}
```
**Resposta (`200`):**
```json
{
  "livro": {
    "ano": 1900,
    "autor": {
      "id": 1,
      "nacionalidade": "Brasileira",
      "nome": "Joaquim Maria Machado de Assis"
    },
    "autor_id": 1,
    "id": 1,
    "titulo": "Dom Casmurro (Edição Revisada)"
  },
  "mensagem": "Livro atualizado com sucesso."
}
```

### 9. Excluir um livro (`DELETE /livros/1`) — `200 OK`
**Header:** `Authorization: Bearer <token_administrador>`
**Resposta (`200`):**
```json
{
  "mensagem": "Livro excluído com sucesso."
}
```

### 10. Cadastrar usuário (`POST /cadastro`) — `201 Created`
**Requisição:**
```json
{
  "nome": "João Silva",
  "email": "joao@biblioteca.com",
  "senha": "123456",
  "perfil": "usuario"
}
```
**Resposta (`201`):**
```json
{
  "mensagem": "Usuário cadastrado com sucesso.",
  "usuario": {
    "email": "joao@biblioteca.com",
    "id": 1,
    "nome": "João Silva",
    "perfil": "usuario"
  }
}
```

### 11. Realizar login e obter o JWT (`POST /login`) — `200 OK`
**Requisição:**
```json
{
  "email": "joao@biblioteca.com",
  "senha": "123456"
}
```
**Resposta (`200`):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5...Jeu-daMFuvKw",
  "mensagem": "Login realizado com sucesso.",
  "usuario": {
    "email": "joao@biblioteca.com",
    "id": 1,
    "nome": "João Silva",
    "perfil": "usuario"
  }
}
```

### 12. Acessar `/perfil` com token válido (`GET /perfil`) — `200 OK`
**Header:** `Authorization: Bearer <token_usuario>`
**Resposta (`200`):**
```json
{
  "usuario": {
    "email": "joao@biblioteca.com",
    "id": 1,
    "nome": "João Silva",
    "perfil": "usuario"
  }
}
```

### 13. Tentar acessar `/perfil` sem token (`GET /perfil`) — `401 Unauthorized`
**Resposta (`401`):**
```json
{
  "detalhes": "Missing Authorization Header",
  "erro": "Token de autenticação ausente."
}
```

### 14. Tentar cadastrar um livro como usuário comum (`POST /livros`) — `403 Forbidden`
**Header:** `Authorization: Bearer <token_usuario>`
**Resposta (`403`):**
```json
{
  "erro": "Acesso negado. Apenas administradores podem cadastrar livros."
}
```

### 16. Tentar consultar registro inexistente (`GET /autores/999` e `GET /livros/999`) — `404 Not Found`
**Resposta (`404`):**
```json
{
  "erro": "Autor não encontrado."
}
```
```json
{
  "erro": "Livro não encontrado."
}
```
