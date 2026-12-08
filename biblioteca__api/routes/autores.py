# Desenvolvido por: Fellipe de Castro Oliveira

import sqlite3
from flask import Blueprint, jsonify, request
from database import get_db_connection

autores_bp = Blueprint("autores", __name__)


@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    """Lista todos os autores cadastrados."""
    conn = get_db_connection()
    autores = conn.execute("SELECT id, nome, nacionalidade FROM autores ORDER BY id").fetchall()
    conn.close()

    resultado = [dict(autor) for autor in autores]
    return jsonify({"autores": resultado, "total": len(resultado)}), 200


@autores_bp.route("/autores/<int:autor_id>", methods=["GET"])
def obter_autor(autor_id):
    """Consulta um autor específico pelo ID."""
    conn = get_db_connection()
    autor = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()
    conn.close()

    if autor is None:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify(dict(autor)), 200


@autores_bp.route("/autores", methods=["POST"])
def criar_autor():
    """Cadastra um novo autor."""
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição JSON inválido ou ausente."}), 400

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")

    if not nome or not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O campo 'nome' é obrigatório."}), 400

    if nacionalidade is not None and not isinstance(nacionalidade, str):
        return jsonify({"erro": "O campo 'nacionalidade' deve ser um texto."}), 400

    nome = nome.strip()
    nacionalidade = nacionalidade.strip() if isinstance(nacionalidade, str) and nacionalidade.strip() else None

    conn = get_db_connection()
    cursor = conn.execute(
        "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
        (nome, nacionalidade),
    )
    novo_id = cursor.lastrowid
    conn.commit()
    autor = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (novo_id,),
    ).fetchone()
    conn.close()

    return jsonify({"mensagem": "Autor cadastrado com sucesso.", "autor": dict(autor)}), 201


@autores_bp.route("/autores/<int:autor_id>", methods=["PUT"])
def atualizar_autor(autor_id):
    """Atualiza os dados de um autor existente."""
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição JSON inválido ou ausente."}), 400

    nome = dados.get("nome")
    nacionalidade = dados.get("nacionalidade")

    if not nome or not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O campo 'nome' é obrigatório."}), 400

    if nacionalidade is not None and not isinstance(nacionalidade, str):
        return jsonify({"erro": "O campo 'nacionalidade' deve ser um texto."}), 400

    conn = get_db_connection()
    autor_existente = conn.execute(
        "SELECT id FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()

    if autor_existente is None:
        conn.close()
        return jsonify({"erro": "Autor não encontrado."}), 404

    nome = nome.strip()
    nacionalidade = nacionalidade.strip() if isinstance(nacionalidade, str) and nacionalidade.strip() else None

    conn.execute(
        "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
        (nome, nacionalidade, autor_id),
    )
    conn.commit()
    autor_atualizado = conn.execute(
        "SELECT id, nome, nacionalidade FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()
    conn.close()

    return jsonify({"mensagem": "Autor atualizado com sucesso.", "autor": dict(autor_atualizado)}), 200


@autores_bp.route("/autores/<int:autor_id>", methods=["DELETE"])
def excluir_autor(autor_id):
    """Exclui um autor existente caso não possua livros vinculados."""
    conn = get_db_connection()
    autor_existente = conn.execute(
        "SELECT id FROM autores WHERE id = ?",
        (autor_id,),
    ).fetchone()

    if autor_existente is None:
        conn.close()
        return jsonify({"erro": "Autor não encontrado."}), 404

    try:
        conn.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify(
            {"erro": "Não é possível excluir o autor pois existem livros vinculados a ele."}
        ), 409

    conn.close()
    return jsonify({"mensagem": "Autor excluído com sucesso."}), 200
