# Desenvolvido por: Fellipe de Castro Oliveira

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt, jwt_required
from database import get_db_connection

livros_bp = Blueprint("livros", __name__)


def _formatar_livro(row):
    """Formata o resultado do JOIN entre livros e autores em um dicionário JSON."""
    return {
        "id": row["id"],
        "titulo": row["titulo"],
        "ano": row["ano"],
        "autor_id": row["autor_id"],
        "autor": {
            "id": row["autor_id"],
            "nome": row["autor_nome"],
            "nacionalidade": row["autor_nacionalidade"],
        },
    }


def _verificar_administrador():
    """Retorna True se o usuário autenticado no JWT possuir perfil 'administrador'."""
    claims = get_jwt()
    return claims.get("perfil") == "administrador"


@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    """Lista todos os livros com os dados dos respectivos autores usando JOIN."""
    conn = get_db_connection()
    rows = conn.execute(
        """
        SELECT
            l.id,
            l.titulo,
            l.ano,
            l.autor_id,
            a.nome AS autor_nome,
            a.nacionalidade AS autor_nacionalidade
        FROM livros l
        INNER JOIN autores a ON l.autor_id = a.id
        ORDER BY l.id
        """
    ).fetchall()
    conn.close()

    resultado = [_formatar_livro(row) for row in rows]
    return jsonify({"livros": resultado, "total": len(resultado)}), 200


@livros_bp.route("/livros/<int:livro_id>", methods=["GET"])
def obter_livro(livro_id):
    """Consulta um livro específico com os dados do autor usando JOIN."""
    conn = get_db_connection()
    row = conn.execute(
        """
        SELECT
            l.id,
            l.titulo,
            l.ano,
            l.autor_id,
            a.nome AS autor_nome,
            a.nacionalidade AS autor_nacionalidade
        FROM livros l
        INNER JOIN autores a ON l.autor_id = a.id
        WHERE l.id = ?
        """,
        (livro_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify(_formatar_livro(row)), 200


@livros_bp.route("/livros", methods=["POST"])
@jwt_required()
def criar_livro():
    """Cadastra um novo livro vinculado a um autor existente (somente administrador)."""
    if not _verificar_administrador():
        return jsonify({"erro": "Acesso negado. Apenas administradores podem cadastrar livros."}), 403

    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição JSON inválido ou ausente."}), 400

    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not titulo or not isinstance(titulo, str) or not titulo.strip():
        return jsonify({"erro": "O campo 'titulo' é obrigatório."}), 400

    if autor_id is None or not isinstance(autor_id, int) or isinstance(autor_id, bool):
        return jsonify({"erro": "O campo 'autor_id' é obrigatório e deve ser um número inteiro."}), 400

    if ano is not None and (not isinstance(ano, int) or isinstance(ano, bool)):
        return jsonify({"erro": "O campo 'ano' deve ser um número inteiro."}), 400

    conn = get_db_connection()
    autor = conn.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if autor is None:
        conn.close()
        return jsonify({"erro": "Autor informado não encontrado."}), 404

    cursor = conn.execute(
        "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
        (titulo.strip(), ano, autor_id),
    )
    novo_id = cursor.lastrowid
    conn.commit()

    row = conn.execute(
        """
        SELECT
            l.id,
            l.titulo,
            l.ano,
            l.autor_id,
            a.nome AS autor_nome,
            a.nacionalidade AS autor_nacionalidade
        FROM livros l
        INNER JOIN autores a ON l.autor_id = a.id
        WHERE l.id = ?
        """,
        (novo_id,),
    ).fetchone()
    conn.close()

    return jsonify({"mensagem": "Livro cadastrado com sucesso.", "livro": _formatar_livro(row)}), 201


@livros_bp.route("/livros/<int:livro_id>", methods=["PUT"])
@jwt_required()
def atualizar_livro(livro_id):
    """Atualiza um livro existente (somente administrador)."""
    if not _verificar_administrador():
        return jsonify({"erro": "Acesso negado. Apenas administradores podem atualizar livros."}), 403

    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição JSON inválido ou ausente."}), 400

    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    if not titulo or not isinstance(titulo, str) or not titulo.strip():
        return jsonify({"erro": "O campo 'titulo' é obrigatório."}), 400

    if autor_id is None or not isinstance(autor_id, int) or isinstance(autor_id, bool):
        return jsonify({"erro": "O campo 'autor_id' é obrigatório e deve ser um número inteiro."}), 400

    if ano is not None and (not isinstance(ano, int) or isinstance(ano, bool)):
        return jsonify({"erro": "O campo 'ano' deve ser um número inteiro."}), 400

    conn = get_db_connection()
    livro_existente = conn.execute("SELECT id FROM livros WHERE id = ?", (livro_id,)).fetchone()
    if livro_existente is None:
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    autor = conn.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if autor is None:
        conn.close()
        return jsonify({"erro": "Autor informado não encontrado."}), 404

    conn.execute(
        "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
        (titulo.strip(), ano, autor_id, livro_id),
    )
    conn.commit()

    row = conn.execute(
        """
        SELECT
            l.id,
            l.titulo,
            l.ano,
            l.autor_id,
            a.nome AS autor_nome,
            a.nacionalidade AS autor_nacionalidade
        FROM livros l
        INNER JOIN autores a ON l.autor_id = a.id
        WHERE l.id = ?
        """,
        (livro_id,),
    ).fetchone()
    conn.close()

    return jsonify({"mensagem": "Livro atualizado com sucesso.", "livro": _formatar_livro(row)}), 200


@livros_bp.route("/livros/<int:livro_id>", methods=["DELETE"])
@jwt_required()
def excluir_livro(livro_id):
    """Exclui um livro existente (somente administrador)."""
    if not _verificar_administrador():
        return jsonify({"erro": "Acesso negado. Apenas administradores podem excluir livros."}), 403

    conn = get_db_connection()
    livro_existente = conn.execute("SELECT id FROM livros WHERE id = ?", (livro_id,)).fetchone()
    if livro_existente is None:
        conn.close()
        return jsonify({"erro": "Livro não encontrado."}), 404

    conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
    conn.commit()
    conn.close()

    return jsonify({"mensagem": "Livro excluído com sucesso."}), 200
