"""
Models: cada classe vira uma tabela no banco de dados (SQLAlchemy).
Cada db.Column vira uma coluna da tabela.
"""

from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

# O objeto db é criado aqui e ligado ao app em app.py (db.init_app(app)).
db = SQLAlchemy()


class Mensagem(db.Model):
    """Mensagem enviada pelo formulário da página Contato."""

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    assunto = db.Column(db.String(100), nullable=False)
    mensagem = db.Column(db.Text, nullable=False)
    criado_em = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Mensagem {self.id} de {self.email}>"


class Promocao(db.Model):
    """Promoção exibida na página Promoções do Mês."""

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(100), nullable=False)
    selo = db.Column(db.String(30), nullable=False)  # ex.: "20% OFF"
    descricao = db.Column(db.Text, nullable=False)
    validade = db.Column(db.String(60), nullable=False)
    ativa = db.Column(db.Boolean, default=True)  # só as ativas aparecem no site

    def __repr__(self):
        return f"<Promocao {self.titulo}>"


class Encomenda(db.Model):
    """Pedido de um livro que não está na loja (página Encomendas)."""

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(20))  # opcional
    titulo_livro = db.Column(db.String(150), nullable=False)
    autor = db.Column(db.String(100))  # opcional
    observacoes = db.Column(db.Text)  # opcional
    status = db.Column(db.String(20), default="pendente")
    criado_em = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f"<Encomenda {self.id}: {self.titulo_livro}>"


# ------------------------------------------------------------
# Catálogo de vendas e pedidos do carrinho
# ------------------------------------------------------------
class Livro(db.Model):
    """Livro disponível no catálogo de vendas da livraria."""

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    preco = db.Column(db.Float, nullable=False)
    imagem = db.Column(db.String(300), nullable=False, default="assets/sample.png")
    criado_em = db.Column(db.DateTime, default=datetime.now)

    itens_pedido = db.relationship("ItemPedido", backref="livro", lazy=True)

    def __repr__(self):
        return f"<Livro {self.id}: {self.nome}>"


class Pedido(db.Model):
    """Pedido finalizado pelo cliente a partir do carrinho."""

    id = db.Column(db.Integer, primary_key=True)
    cliente_nome = db.Column(db.String(100), nullable=False)
    cliente_email = db.Column(db.String(120), nullable=False)
    total = db.Column(db.Float, nullable=False, default=0.0)
    status = db.Column(db.String(20), nullable=False, default="novo")
    criado_em = db.Column(db.DateTime, default=datetime.now)

    itens = db.relationship("ItemPedido", backref="pedido", cascade="all, delete-orphan", lazy=True)

    def __repr__(self):
        return f"<Pedido {self.id} ({self.cliente_nome})>"


class ItemPedido(db.Model):
    """Item pertencente a um Pedido finalizado."""

    id = db.Column(db.Integer, primary_key=True)
    pedido_id = db.Column(db.Integer, db.ForeignKey("pedido.id"), nullable=False)
    livro_id = db.Column(db.Integer, db.ForeignKey("livro.id"), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False, default=1)
    preco_unitario = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f"<ItemPedido pedido={self.pedido_id} livro={self.livro_id} qtd={self.quantidade}>"