# Desenvolvido por: Fellipe de Castro Oliveira

import sqlite3
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_db_connection

auth_bp = Blueprint("auth", __name__)

PERFIS_VALIDOS = ("usuario", "administrador")


@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    """Cadastra um novo usuário com senha criptografada via generate_password_hash()."""
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição JSON inválido ou ausente."}), 400

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "usuario")

    if not nome or not isinstance(nome, str) or not nome.strip():
        return jsonify({"erro": "O campo 'nome' é obrigatório."}), 400

    if not email or not isinstance(email, str) or not email.strip():
        return jsonify({"erro": "O campo 'email' é obrigatório."}), 400

    if not senha or not isinstance(senha, str) or len(senha) < 4:
        return jsonify({"erro": "O campo 'senha' é obrigatório e deve ter pelo menos 4 caracteres."}), 400

    if perfil not in PERFIS_VALIDOS:
        return jsonify({"erro": "O campo 'perfil' deve ser 'usuario' ou 'administrador'."}), 400

    senha_hash = generate_password_hash(senha)
    conn = get_db_connection()

    try:
        cursor = conn.execute(
            "INSERT INTO usuarios (nome, email, senha, perfil) VALUES (?, ?, ?, ?)",
            (nome.strip(), email.strip().lower(), senha_hash, perfil),
        )
        novo_id = cursor.lastrowid
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"erro": "Já existe um usuário cadastrado com este e-mail."}), 409

    usuario = conn.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (novo_id,),
    ).fetchone()
    conn.close()

    return jsonify({"mensagem": "Usuário cadastrado com sucesso.", "usuario": dict(usuario)}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """Autentica um usuário e retorna um token JWT."""
    dados = request.get_json(silent=True)
    if not dados:
        return jsonify({"erro": "Corpo da requisição JSON inválido ou ausente."}), 400

    email = dados.get("email")
    senha = dados.get("senha")

    if not email or not senha or not isinstance(email, str) or not isinstance(senha, str):
        return jsonify({"erro": "Os campos 'email' e 'senha' são obrigatórios."}), 400

    conn = get_db_connection()
    usuario = conn.execute(
        "SELECT id, nome, email, senha, perfil FROM usuarios WHERE email = ?",
        (email.strip().lower(),),
    ).fetchone()
    conn.close()

    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "E-mail ou senha inválidos."}), 401

    token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={
            "nome": usuario["nome"],
            "email": usuario["email"],
            "perfil": usuario["perfil"],
        },
    )

    return jsonify(
        {
            "mensagem": "Login realizado com sucesso.",
            "access_token": token,
            "usuario": {
                "id": usuario["id"],
                "nome": usuario["nome"],
                "email": usuario["email"],
                "perfil": usuario["perfil"],
            },
        }
    ), 200


@auth_bp.route("/perfil", methods=["GET"])
@jwt_required()
def perfil():
    """Retorna os dados do usuário autenticado pelo token JWT."""
    usuario_id = get_jwt_identity()
    conn = get_db_connection()
    usuario = conn.execute(
        "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?",
        (usuario_id,),
    ).fetchone()
    conn.close()

    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify({"usuario": dict(usuario)}), 200
