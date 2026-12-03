"""
Livraria Entrelinhas - aplicação Flask.

Para rodar localmente:
    pip install -r requirements.txt
    flask run --debug
"""

import logging
import os

from dotenv import load_dotenv
from flask import Flask, render_template, request

# ------------------------------------------------------------
# 1. Configuração (.env)
# ------------------------------------------------------------
# load_dotenv() lê o arquivo .env e coloca as variáveis em os.environ.
# Assim, senhas e chaves ficam fora do código (e fora do GitHub).
load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "chave-de-desenvolvimento")


# ------------------------------------------------------------
# 2. Log
# ------------------------------------------------------------
# Tudo que for registrado com app.logger vai para logs/app.log
# (e também aparece no terminal). Útil para depurar erros.
PASTA_LOGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
os.makedirs(PASTA_LOGS, exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(PASTA_LOGS, "app.log"), encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


@app.after_request
def registrar_acesso(resposta):
    """Roda depois de cada requisição e anota no log quem acessou o quê."""
    if not request.path.startswith("/static"):  # ignora CSS, JS e imagens
        app.logger.info("%s %s -> %s", request.method, request.path, resposta.status_code)
    return resposta


# ------------------------------------------------------------
# 3. Rotas (uma para cada página do site)
# ------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


@app.route("/servicos")
def servicos():
    return render_template("servicos.html")


@app.route("/promocoes")
def promocoes():
    # Etapa 2: as promoções passarão a vir do banco de dados.
    return render_template("promocoes.html")


@app.route("/endereco")
def endereco():
    return render_template("endereco.html")


@app.route("/contato")
def contato():
    # Etapa 2: esta rota também vai aceitar POST e salvar a mensagem no banco.
    return render_template("contato.html")


if __name__ == "__main__":
    app.run(debug=True)
