"""
Livraria Entrelinhas - aplicação Flask.

Para rodar localmente:
    pip install -r requirements.txt
    flask run --debug
"""

import hmac
import logging
import os
from datetime import timedelta
from functools import wraps
from logging.handlers import RotatingFileHandler

from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for

from flask_wtf.csrf import generate_csrf, validate_csrf
from wtforms.validators import ValidationError

from forms import ContatoForm, EncomendaForm, LoginForm, PromocaoForm, StatusEncomendaForm
from models import Encomenda, Mensagem, Promocao, db

# ------------------------------------------------------------
# 1. Configuração (.env)
# ------------------------------------------------------------
# load_dotenv() lê o arquivo .env e coloca as variáveis em os.environ.
# Assim, senhas e chaves ficam fora do código (e fora do GitHub).
# Passamos o caminho completo do .env (na mesma pasta deste arquivo) porque,
# em servidores como o PythonAnywhere, o app não roda a partir da pasta do projeto.
PASTA_PROJETO = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(PASTA_PROJETO, ".env"))

app = Flask(__name__)
# sem fallback: sem SECRET_KEY a sessao fica forjavel
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY nao definida no .env")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
# COOKIE_SECURE=1 no PythonAnywhere (https), desligado no http local
app.config["SESSION_COOKIE_SECURE"] = os.getenv("COOKIE_SECURE", "").lower() in ("1", "true", "yes")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=2)

# Senha da área administrativa. Se não estiver no .env, o admin fica bloqueado.
ADMIN_SENHA = os.getenv("ADMIN_SENHA", "")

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
PASTA_LOGS = os.path.join(PASTA_PROJETO, "logs")
os.makedirs(PASTA_LOGS, exist_ok=True)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        # gira o arquivo para não encher o disco
        RotatingFileHandler(os.path.join(PASTA_LOGS, "app.log"), maxBytes=1024 * 1024, backupCount=5, encoding="utf-8"),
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



# ------------------------------------------------------------
# 5. Área administrativa (consulta do que foi gravado no banco)
# ------------------------------------------------------------
def login_obrigatorio(rota):
    """Decorator: só deixa acessar a rota quem já fez login no admin."""
    @wraps(rota)
    def verificar(*args, **kwargs):
        if not session.get("admin"):
            flash("Faça login para acessar a área administrativa.", "warning")
            return redirect(url_for("admin_login"))
        return rota(*args, **kwargs)
    return verificar


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    form = LoginForm()

    if form.validate_on_submit():
        # compare_digest compara as senhas de forma segura (tempo constante).
        if ADMIN_SENHA and hmac.compare_digest(form.senha.data, ADMIN_SENHA):
            session.clear()  # renova o id da sessao no login
            session.permanent = True
            session["admin"] = True  # fica guardado no cookie da sessão
            app.logger.info("Login no admin realizado")
            return redirect(url_for("admin"))

        app.logger.warning("Tentativa de login no admin com senha incorreta")
        flash("Senha incorreta.", "danger")

    return render_template("admin_login.html", form=form)


@app.route("/admin")
@login_obrigatorio
def admin():
    # order_by(...desc()) mostra os registros mais recentes primeiro.
    enc = request.args.get("pagina", 1, type=int)
    msg = request.args.get("pagina_msg", 1, type=int)
    encomendas = Encomenda.query.order_by(Encomenda.criado_em.desc()).paginate(page=enc, per_page=20, error_out=False)
    mensagens = Mensagem.query.order_by(Mensagem.criado_em.desc()).paginate(page=msg, per_page=20, error_out=False)
    forms_status = {
        e.id: StatusEncomendaForm(encomenda_id=e.id, status=e.status)
        for e in encomendas
    }
    promocoes = Promocao.query.order_by(Promocao.id).all()
    return render_template("admin.html", mensagens=mensagens, encomendas=encomendas, promocoes=promocoes, forms_status=forms_status, token_exclusao=generate_csrf())


@app.route("/admin/encomenda/<int:encomenda_id>/status", methods=["POST"])
@login_obrigatorio
def admin_encomenda_status(encomenda_id):
    encomenda = Encomenda.query.get_or_404(encomenda_id)
    form = StatusEncomendaForm()
    if form.validate_on_submit():
        encomenda.status = form.status.data
        db.session.commit()
        app.logger.info("Encomenda #%d com status %s", encomenda.id, encomenda.status)
        flash(f"Encomenda atualizada para {form.status.data}.", "success")
    else:
        flash("Não foi possível atualizar o status.", "danger")
    return redirect(url_for("admin", pagina=request.args.get("pagina", 1, type=int)))


@app.route("/admin/promocao/nova", methods=["GET", "POST"])
@login_obrigatorio
def admin_promocao_nova():
    form = PromocaoForm()
    if form.validate_on_submit():
        nova = Promocao(
            titulo=form.titulo.data,
            selo=form.selo.data,
            descricao=form.descricao.data,
            validade=form.validade.data,
            ativa=bool(form.ativa.data),
        )
        db.session.add(nova)
        db.session.commit()
        app.logger.info("Nova promoção #%d: %s", nova.id, nova.titulo)
        flash("Promoção criada.", "success")
        return redirect(url_for("admin"))
    return render_template("promocao_form.html", form=form, operacao="Nova promoção")


@app.route("/admin/promocao/<int:promocao_id>/editar", methods=["GET", "POST"])
@login_obrigatorio
def admin_promocao_editar(promocao_id):
    promocao = Promocao.query.get_or_404(promocao_id)
    form = PromocaoForm(obj=promocao)
    if form.validate_on_submit():
        promocao.titulo = form.titulo.data
        promocao.selo = form.selo.data
        promocao.descricao = form.descricao.data
        promocao.validade = form.validade.data
        promocao.ativa = bool(form.ativa.data)
        db.session.commit()
        app.logger.info("Promoção #%d atualizada: %s", promocao.id, promocao.titulo)
        flash("Promoção atualizada.", "success")
        return redirect(url_for("admin"))
    return render_template("promocao_form.html", form=form, operacao="Editar promoção")


@app.route("/admin/promocao/<int:promocao_id>/excluir", methods=["POST"])
@login_obrigatorio
def admin_promocao_excluir(promocao_id):
    promocao = Promocao.query.get_or_404(promocao_id)
    try:
        validate_csrf(request.form.get("csrf_token", ""))
    except ValidationError:
        flash("Token inválido.", "danger")
        return redirect(url_for("admin"))
    app.logger.info("Promoção #%d excluída: %s", promocao.id, promocao.titulo)
    db.session.delete(promocao)
    db.session.commit()
    flash("Promoção excluída.", "info")
    return redirect(url_for("admin"))


@app.route("/admin/sair")
def admin_sair():
    session.clear()
    flash("Você saiu da área administrativa.", "info")
    return redirect(url_for("index"))


@app.route("/health")
def saude():
    return jsonify(status="ok")


# ------------------------------------------------------------
# 6. Páginas de erro
# ------------------------------------------------------------
@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    app.logger.warning("Página não encontrada: %s", request.path)
    return render_template("erro.html", codigo=404,
                           mensagem="A página que você procura não existe."), 404


@app.errorhandler(500)
def erro_interno(erro):
    # O Flask já registra o erro completo (traceback) no log.
    db.session.rollback()  # desfaz alterações pela metade no banco
    return render_template("erro.html", codigo=500,
                           mensagem="Ocorreu um erro inesperado. Tente novamente em instantes."), 500


# ------------------------------------------------------------
# Catálogo de vendas, carrinho e dashboard admin
# ------------------------------------------------------------
from forms import CarrinhoQuantidadeForm, FinalizarPedidoForm, LivroForm
from models import ItemPedido, Livro, Pedido

LIVROS_INICIAIS = [
    Livro(nome="Dom Casmurro", preco=39.90, imagem="assets/sample.png"),
    Livro(nome="Memórias Póstumas de Brás Cubas", preco=42.00, imagem="assets/sample.png"),
    Livro(nome="Capitães da Areia", preco=44.50, imagem="assets/sample.png"),
    Livro(nome="Vidas Secas", preco=37.00, imagem="assets/sample.png"),
    Livro(nome="O Cortiço", preco=38.90, imagem="assets/sample.png"),
    Livro(nome="A Hora da Estrela", preco=35.50, imagem="assets/sample.png"),
    Livro(nome="Grande Sertão: Veredas", preco=69.90, imagem="assets/sample.png"),
    Livro(nome="O Alienista", preco=29.90, imagem="assets/sample.png"),
    Livro(nome="Iracema", preco=31.00, imagem="assets/sample.png"),
    Livro(nome="Auto da Compadecida", preco=34.90, imagem="assets/sample.png"),
    Livro(nome="1984", preco=49.90, imagem="assets/sample.png"),
    Livro(nome="A Revolução dos Bichos", preco=28.90, imagem="assets/sample.png"),
]

with app.app_context():
    db.create_all()
    if Livro.query.count() == 0:
        db.session.add_all(LIVROS_INICIAIS)
        db.session.commit()
        app.logger.info("Banco criado com %d livros iniciais", len(LIVROS_INICIAIS))


def _obter_carrinho():
    carrinho = session.get("carrinho")
    if not isinstance(carrinho, dict):
        carrinho = {}
        session["carrinho"] = carrinho
    return carrinho


def _normalizar_imagem(valor_imagem):
    imagem = (valor_imagem or "").strip()
    if not imagem:
        return url_for("static", filename="assets/sample.png")
    if imagem.startswith(("http://", "https://")):
        return imagem
    caminho_limpo = imagem.lstrip("/")
    if caminho_limpo.startswith("static/"):
        caminho_limpo = caminho_limpo[len("static/"):]
    return url_for("static", filename=caminho_limpo)


@app.context_processor
def _contexto_catalogo_e_carrinho():
    carrinho = _obter_carrinho()
    total_itens = sum(int(qtd) for qtd in carrinho.values() if int(qtd) > 0)
    return {
        "total_itens_carrinho": total_itens,
        "url_imagem_livro": _normalizar_imagem,
        "formatar_moeda": lambda valor: f"R$ {float(valor or 0):.2f}".replace(".", ","),
    }


@app.route("/catalogo")
def catalogo():
    pagina = request.args.get("pagina", 1, type=int)
    paginacao = Livro.query.order_by(Livro.id.desc()).paginate(page=pagina, per_page=10, error_out=False)
    return render_template("catalogo.html", paginacao=paginacao, livros=paginacao.items)


@app.route("/carrinho")
def carrinho():
    carrinho_sessao = _obter_carrinho()
    itens = []
    subtotal = 0.0

    for livro_id_str, qtd in list(carrinho_sessao.items()):
        quantidade = int(qtd or 0)
        if quantidade <= 0:
            carrinho_sessao.pop(livro_id_str, None)
            continue
        livro = db.session.get(Livro, int(livro_id_str))
        if not livro:
            carrinho_sessao.pop(livro_id_str, None)
            continue
        total_item = round(livro.preco * quantidade, 2)
        subtotal = round(subtotal + total_item, 2)
        itens.append({
            "livro": livro,
            "quantidade": quantidade,
            "form_qtd": CarrinhoQuantidadeForm(quantidade=quantidade),
            "total_item": total_item,
        })

    session.modified = True
    return render_template("carrinho.html", itens=itens, subtotal=subtotal, form_pedido=FinalizarPedidoForm())


@app.route("/carrinho/adicionar/<int:livro_id>", methods=["POST"])
def carrinho_adicionar(livro_id):
    livro = Livro.query.get_or_404(livro_id)
    try:
        validate_csrf(request.form.get("csrf_token", ""))
    except ValidationError:
        flash("Token inválido.", "danger")
        return redirect(url_for("catalogo"))
    carrinho_sessao = _obter_carrinho()
    chave = str(livro.id)
    carrinho_sessao[chave] = int(carrinho_sessao.get(chave, 0)) + 1
    session.modified = True
    app.logger.info("Livro #%d (%s) adicionado ao carrinho", livro.id, livro.nome)
    flash(f'"{livro.nome}" foi adicionado ao carrinho.', "success")
    destino = request.referrer or url_for("catalogo")
    if destino.startswith(request.host_url):
        return redirect(destino)
    return redirect(url_for("catalogo"))


@app.route("/carrinho/atualizar/<int:livro_id>", methods=["POST"])
def carrinho_atualizar(livro_id):
    livro = Livro.query.get_or_404(livro_id)
    form = CarrinhoQuantidadeForm()
    if form.validate_on_submit():
        qtd = int(form.quantidade.data)
        carrinho_sessao = _obter_carrinho()
        chave = str(livro.id)
        if qtd <= 0:
            carrinho_sessao.pop(chave, None)
            flash(f'"{livro.nome}" removido do carrinho.', "info")
        else:
            carrinho_sessao[chave] = qtd
            flash(f'Quantidade de "{livro.nome}" atualizada para {qtd}.', "success")
        session.modified = True
        app.logger.info("Carrinho atualizado: livro #%d qtd=%d", livro.id, qtd)
    else:
        flash("Quantidade inválida.", "danger")
    return redirect(url_for("carrinho"))


@app.route("/carrinho/remover/<int:livro_id>", methods=["POST"])
def carrinho_remover(livro_id):
    livro = Livro.query.get_or_404(livro_id)
    try:
        validate_csrf(request.form.get("csrf_token", ""))
    except ValidationError:
        flash("Token inválido.", "danger")
        return redirect(url_for("carrinho"))
    carrinho_sessao = _obter_carrinho()
    carrinho_sessao.pop(str(livro.id), None)
    session.modified = True
    app.logger.info("Livro #%d removido do carrinho", livro.id)
    flash(f'"{livro.nome}" removido do carrinho.', "info")
    return redirect(url_for("carrinho"))


@app.route("/carrinho/finalizar", methods=["POST"])
def carrinho_finalizar():
    form = FinalizarPedidoForm()
    carrinho_sessao = _obter_carrinho()

    if not carrinho_sessao:
        flash("Seu carrinho está vazio.", "warning")
        return redirect(url_for("catalogo"))

    if not form.validate_on_submit():
        app.logger.warning("Erro ao finalizar pedido no carrinho: %s", form.errors)
        flash("Preencha seu nome e um e-mail válido para concluir o pedido.", "danger")
        return redirect(url_for("carrinho"))

    itens_para_gravar = []
    total_pedido = 0.0
    for livro_id_str, qtd in carrinho_sessao.items():
        quantidade = int(qtd or 0)
        livro = db.session.get(Livro, int(livro_id_str))
        if livro and quantidade > 0:
            valor_item = round(livro.preco * quantidade, 2)
            total_pedido = round(total_pedido + valor_item, 2)
            itens_para_gravar.append((livro, quantidade, livro.preco))

    if not itens_para_gravar:
        session["carrinho"] = {}
        flash("Os itens do carrinho não estão mais disponíveis.", "warning")
        return redirect(url_for("catalogo"))

    novo_pedido = Pedido(
        cliente_nome=form.cliente_nome.data,
        cliente_email=form.cliente_email.data,
        total=total_pedido,
        status="novo",
    )
    db.session.add(novo_pedido)
    db.session.flush()

    for livro, quantidade, preco_unitario in itens_para_gravar:
        db.session.add(ItemPedido(
            pedido_id=novo_pedido.id,
            livro_id=livro.id,
            quantidade=quantidade,
            preco_unitario=preco_unitario,
        ))

    db.session.commit()
    session["carrinho"] = {}
    app.logger.info("Pedido #%d finalizado por %s (total R$ %.2f)", novo_pedido.id, novo_pedido.cliente_email, novo_pedido.total)
    flash(f"Pedido #{novo_pedido.id} registrado com sucesso! Entraremos em contato pelo e-mail informado.", "success")
    return redirect(url_for("carrinho"))


@app.route("/admin/livro/novo", methods=["GET", "POST"])
@login_obrigatorio
def admin_livro_novo():
    form = LivroForm()
    if form.validate_on_submit():
        novo = Livro(
            nome=form.nome.data.strip(),
            preco=float(form.preco.data),
            imagem=(form.imagem.data or "").strip() or "assets/sample.png",
        )
        db.session.add(novo)
        db.session.commit()
        app.logger.info("Novo livro #%d cadastrado: %s", novo.id, novo.nome)
        flash("Livro cadastrado no catálogo.", "success")
        return redirect(url_for("admin"))
    return render_template("livro_form.html", form=form, operacao="Novo livro")


@app.route("/admin/livro/<int:livro_id>/editar", methods=["GET", "POST"])
@login_obrigatorio
def admin_livro_editar(livro_id):
    livro = Livro.query.get_or_404(livro_id)
    form = LivroForm(obj=livro)
    if form.validate_on_submit():
        livro.nome = form.nome.data.strip()
        livro.preco = float(form.preco.data)
        livro.imagem = (form.imagem.data or "").strip() or "assets/sample.png"
        db.session.commit()
        app.logger.info("Livro #%d atualizado: %s", livro.id, livro.nome)
        flash("Livro atualizado.", "success")
        return redirect(url_for("admin"))
    return render_template("livro_form.html", form=form, operacao="Editar livro")


@app.route("/admin/livro/<int:livro_id>/excluir", methods=["POST"])
@login_obrigatorio
def admin_livro_excluir(livro_id):
    livro = Livro.query.get_or_404(livro_id)
    try:
        validate_csrf(request.form.get("csrf_token", ""))
    except ValidationError:
        flash("Token inválido.", "danger")
        return redirect(url_for("admin"))
    if ItemPedido.query.filter_by(livro_id=livro.id).count() > 0:
        flash("Não é possível excluir um livro que já consta em pedidos registrados.", "warning")
        return redirect(url_for("admin"))
    app.logger.info("Livro #%d excluído: %s", livro.id, livro.nome)
    db.session.delete(livro)
    db.session.commit()
    flash("Livro removido do catálogo.", "info")
    return redirect(url_for("admin"))


@app.route("/admin", endpoint="admin")
@login_obrigatorio
def admin_dashboard():
    enc = request.args.get("pagina", 1, type=int)
    msg = request.args.get("pagina_msg", 1, type=int)
    pag_livros = request.args.get("pagina_livro", 1, type=int)
    pag_pedidos = request.args.get("pagina_pedido", 1, type=int)

    encomendas = Encomenda.query.order_by(Encomenda.criado_em.desc()).paginate(page=enc, per_page=20, error_out=False)
    mensagens = Mensagem.query.order_by(Mensagem.criado_em.desc()).paginate(page=msg, per_page=20, error_out=False)
    livros = Livro.query.order_by(Livro.id.desc()).paginate(page=pag_livros, per_page=10, error_out=False)
    pedidos = Pedido.query.order_by(Pedido.criado_em.desc()).paginate(page=pag_pedidos, per_page=20, error_out=False)

    forms_status = {
        e.id: StatusEncomendaForm(encomenda_id=e.id, status=e.status)
        for e in encomendas
    }
    promocoes = Promocao.query.order_by(Promocao.id).all()
    resumo = {
        "total_livros": Livro.query.count(),
        "total_promocoes": Promocao.query.count(),
        "promocoes_ativas": Promocao.query.filter_by(ativa=True).count(),
        "total_encomendas": Encomenda.query.count(),
        "total_mensagens": Mensagem.query.count(),
        "total_pedidos": Pedido.query.count(),
    }
    return render_template(
        "admin.html",
        resumo=resumo,
        mensagens=mensagens,
        encomendas=encomendas,
        promocoes=promocoes,
        livros=livros,
        pedidos=pedidos,
        forms_status=forms_status,
        token_exclusao=generate_csrf(),
    )


if __name__ == "__main__":
    app.run(debug=True)