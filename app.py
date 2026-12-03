"""
Livraria Entrelinhas - aplicação Flask.

Para rodar localmente:
    pip install -r requirements.txt
    flask run --debug
"""

import logging
import os

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, url_for

from forms import ContatoForm, EncomendaForm
from models import Encomenda, Mensagem, Promocao, db

# ------------------------------------------------------------
# 1. Configuração (.env)
# ------------------------------------------------------------
# load_dotenv() lê o arquivo .env e coloca as variáveis em os.environ.
# Assim, senhas e chaves ficam fora do código (e fora do GitHub).
load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "chave-de-desenvolvimento")

# Endereço do banco. Por padrão usa SQLite: um arquivo entrelinhas.db
# criado na pasta instance/ do projeto (não precisa instalar nada).
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///entrelinhas.db")

# Liga o objeto db (definido em models.py) a este app.
db.init_app(app)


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
# 3. Banco de dados
# ------------------------------------------------------------
# Promoções que já existiam no site estático. Entram no banco na primeira
# vez que o app roda, para a página de promoções não ficar vazia.
PROMOCOES_INICIAIS = [
    Promocao(titulo="Combo Clássicos", selo="20% OFF",
             descricao="Leve 3 clássicos da literatura por um preço especial e monte sua estante dos sonhos.",
             validade="Válido até o fim do mês"),
    Promocao(titulo="10% de Desconto", selo="Cupom LEIA10",
             descricao="Use o cupom LEIA10 e ganhe 10% de desconto em compras acima de R$ 80.",
             validade="Válido até o fim do mês"),
    Promocao(titulo="Clube do Livro", selo="15% OFF",
             descricao="Membros do Clube de Leitura ganham 15% de desconto em todas as compras na loja.",
             validade="Promoção fixa para associados"),
]

with app.app_context():
    db.create_all()  # cria as tabelas que ainda não existem
    if Promocao.query.count() == 0:
        db.session.add_all(PROMOCOES_INICIAIS)
        db.session.commit()
        app.logger.info("Banco criado com %d promoções iniciais", len(PROMOCOES_INICIAIS))


# ------------------------------------------------------------
# 4. Rotas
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
    # Busca no banco só as promoções ativas.
    lista = Promocao.query.filter_by(ativa=True).all()
    return render_template("promocoes.html", promocoes=lista)


@app.route("/endereco")
def endereco():
    return render_template("endereco.html")


@app.route("/contato", methods=["GET", "POST"])
def contato():
    form = ContatoForm()

    # validate_on_submit() só é True quando o formulário foi enviado (POST)
    # e todos os campos passaram nas regras definidas em forms.py.
    if form.validate_on_submit():
        nova = Mensagem(
            nome=form.nome.data,
            email=form.email.data,
            assunto=form.assunto.data,
            mensagem=form.mensagem.data,
        )
        db.session.add(nova)
        db.session.commit()
        app.logger.info("Nova mensagem de contato #%d (%s)", nova.id, nova.email)

        flash("Mensagem enviada! Responderemos em breve pelo seu e-mail.", "success")
        # Redireciona para não reenviar o formulário se a página for recarregada.
        return redirect(url_for("contato"))

    if form.errors:
        app.logger.warning("Formulário de contato com erros: %s", form.errors)

    return render_template("contato.html", form=form)


@app.route("/encomenda", methods=["GET", "POST"])
def encomenda():
    form = EncomendaForm()

    if form.validate_on_submit():
        nova = Encomenda(
            nome=form.nome.data,
            email=form.email.data,
            telefone=form.telefone.data,
            titulo_livro=form.titulo_livro.data,
            autor=form.autor.data,
            observacoes=form.observacoes.data,
        )
        db.session.add(nova)
        db.session.commit()
        app.logger.info("Nova encomenda #%d: %s", nova.id, nova.titulo_livro)

        flash(f'Encomenda de "{nova.titulo_livro}" registrada! Avisaremos quando o livro chegar.', "success")
        return redirect(url_for("encomenda"))

    if form.errors:
        app.logger.warning("Formulário de encomenda com erros: %s", form.errors)

    return render_template("encomenda.html", form=form)


if __name__ == "__main__":
    app.run(debug=True)
