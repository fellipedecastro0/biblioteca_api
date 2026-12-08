# Desenvolvido por: Fellipe de Castro Oliveira

import os
from datetime import timedelta
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from database import init_db
from routes import auth_bp, autores_bp, livros_bp


def create_app():
    """Cria e configura a aplicação Flask com Blueprints, JWT e tratamento global de erros."""
    app = Flask(__name__)

    app.config["JWT_SECRET_KEY"] = os.environ.get(
        "JWT_SECRET_KEY", "chave-secreta-biblioteca-api-altere-em-producao"
    )
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)
    app.config["JSON_SORT_KEYS"] = False

    jwt = JWTManager(app)

    # Inicializa o banco de dados SQLite
    init_db()

    # Registra os Blueprints
    app.register_blueprint(autores_bp)
    app.register_blueprint(livros_bp)
    app.register_blueprint(auth_bp)

    # Callbacks padronizados do JWT
    @jwt.unauthorized_loader
    def token_ausente_callback(motivo):
        return jsonify({"erro": "Token de autenticação ausente.", "detalhes": motivo}), 401

    @jwt.invalid_token_loader
    def token_invalido_callback(motivo):
        return jsonify({"erro": "Token de autenticação inválido.", "detalhes": motivo}), 401

    @jwt.expired_token_loader
    def token_expirado_callback(jwt_header, jwt_payload):
        return jsonify({"erro": "Token de autenticação expirado."}), 401

    # Tratamento global de erros HTTP
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"erro": "Requisição inválida."}), 400

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({"erro": "Recurso ou rota não encontrada."}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"erro": "Método HTTP não permitido para esta rota."}), 405

    @app.errorhandler(500)
    def internal_server_error(error):
        return jsonify({"erro": "Erro interno no servidor."}), 500

    @app.route("/", methods=["GET"])
    def index():
        return jsonify(
            {
                "mensagem": "API REST da Biblioteca funcionando corretamente.",
                "rotas": {
                    "autores": "/autores",
                    "livros": "/livros",
                    "cadastro": "/cadastro",
                    "login": "/login",
                    "perfil": "/perfil",
                },
            }
        ), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
