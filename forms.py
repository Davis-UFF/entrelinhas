"""
Forms: cada classe descreve um formulário e suas regras de validação (Flask-WTF).
O Flask-WTF também protege os formulários contra CSRF automaticamente.
"""

from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, HiddenField, PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional


class ContatoForm(FlaskForm):
    nome = StringField("Nome", validators=[
        DataRequired("Informe seu nome."),
        Length(max=100),
    ])
    email = EmailField("E-mail", validators=[
        DataRequired("Informe seu e-mail."),
        Email("Informe um e-mail válido (ex.: nome@dominio.com)."),
        Length(max=120),
    ])
    assunto = StringField("Assunto", validators=[
        DataRequired("Informe o assunto da mensagem."),
        Length(max=100),
    ])
    mensagem = TextAreaField("Mensagem", validators=[
        DataRequired("Escreva sua mensagem."),
        Length(max=1000),
    ])
    enviar = SubmitField("Enviar Mensagem")


class EncomendaForm(FlaskForm):
    nome = StringField("Nome", validators=[
        DataRequired("Informe seu nome."),
        Length(max=100),
    ])
    email = EmailField("E-mail", validators=[
        DataRequired("Informe seu e-mail."),
        Email("Informe um e-mail válido (ex.: nome@dominio.com)."),
        Length(max=120),
    ])
    telefone = StringField("Telefone (opcional)", validators=[Optional(), Length(max=20)])
    titulo_livro = StringField("Título do livro", validators=[
        DataRequired("Informe o título do livro."),
        Length(max=150),
    ])
    autor = StringField("Autor (opcional)", validators=[Optional(), Length(max=100)])
    observacoes = TextAreaField("Observações (opcional)", validators=[Optional(), Length(max=500)])
    enviar = SubmitField("Fazer Encomenda")


class LoginForm(FlaskForm):
    """Senha para entrar na área administrativa (definida no .env)."""

    senha = PasswordField("Senha", validators=[DataRequired("Informe a senha.")])
    enviar = SubmitField("Entrar")


class StatusEncomendaForm(FlaskForm):
    encomenda_id = HiddenField(validators=[DataRequired()])
    status = SelectField("Status", choices=[
        ("pendente", "Pendente"),
        ("pronta", "Pronta"),
        ("entregue", "Entregue"),
    ], validators=[DataRequired()])
    enviar = SubmitField("Atualizar")


class PromocaoForm(FlaskForm):
    titulo = StringField("Título", validators=[
        DataRequired("Informe o título da promoção."),
        Length(max=100),
    ])
    selo = StringField("Selo", validators=[
        DataRequired("Informe o selo da promoção."),
        Length(max=30),
    ])
    descricao = TextAreaField("Descrição", validators=[
        DataRequired("Informe a descrição da promoção."),
        Length(max=1000),
    ])
    validade = StringField("Validade", validators=[
        DataRequired("Informe a validade da promoção."),
        Length(max=60),
    ])
    ativa = BooleanField("Ativa (visível no site)")
    enviar = SubmitField("Salvar")


# ------------------------------------------------------------
# Formulários de livros, carrinho e finalização de pedido
# ------------------------------------------------------------
from wtforms import FloatField, IntegerField
from wtforms.validators import NumberRange


class LivroForm(FlaskForm):
    nome = StringField("Nome do livro", validators=[
        DataRequired("Informe o nome do livro."),
        Length(max=150),
    ])
    preco = FloatField("Preço (R$)", validators=[
        DataRequired("Informe o preço do livro."),
        NumberRange(min=0.01, message="O preço deve ser maior que zero."),
    ])
    imagem = StringField("URL ou caminho da imagem (ex.: assets/sample.png ou https://...)", validators=[
        Optional(),
        Length(max=300),
    ])
    enviar = SubmitField("Salvar")


class CarrinhoQuantidadeForm(FlaskForm):
    quantidade = IntegerField("Quantidade", validators=[
        DataRequired("Informe a quantidade."),
        NumberRange(min=0, max=99, message="Quantidade inválida."),
    ])
    enviar = SubmitField("Atualizar")


class FinalizarPedidoForm(FlaskForm):
    cliente_nome = StringField("Seu nome", validators=[
        DataRequired("Informe seu nome."),
        Length(max=100),
    ])
    cliente_email = EmailField("Seu e-mail", validators=[
        DataRequired("Informe seu e-mail."),
        Email("Informe um e-mail válido (ex.: nome@dominio.com)."),
        Length(max=120),
    ])
    enviar = SubmitField("Finalizar Pedido")