# Desenvolvido por: Fellipe de Castro Oliveira

from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp

__all__ = ["autores_bp", "livros_bp", "auth_bp"]
