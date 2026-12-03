# Entrelinhas

**Universidade Federal Fluminense**  
**Disciplina:** Programação Web  
**Professor:** Prof. José Viterbo Filho

---

### Integrantes do Grupo

- Davis Esmael
- Débora Barbosa
- João Pedro Souza
- João Victor Amaral
- Pedro de Araujo Salgado Lopes
- Rafael Lucio Carvalho

---

### Tema

Site institucional de uma livraria fictícia chamada **Livraria Entrelinhas**, uma loja de bairro voltada para a venda de livros e para um espaço de leitura e convivência.

---

### Descrição do Site

O site apresenta a livraria e reúne, de forma simples e organizada, as informações que um cliente precisa antes de visitar a loja: quem somos, o que oferecemos, as promoções do momento, onde estamos e como entrar em contato. A navegação é direta, com um menu para cada uma das páginas descritas abaixo.

#### Páginas do Site:

| Página        | Conteúdo                                                                      |
| :------------ | :---------------------------------------------------------------------------- |
| **Sobre**     | História da livraria, missão e proposta do espaço de leitura.                 |
| **Serviços**  | Venda de livros, encomendas de títulos, clube de leitura e café literário.    |
| **Promoções** | Ofertas e campanhas ativas, como combos de livros, cupons e descontos do mês. |
| **Endereço**  | Localização da loja, horário de funcionamento e mapa de como chegar.          |
| **Contato**   | Formulário de contato, telefone, e-mail e links das redes sociais.            |

---

### Tecnologias

- **Front-end:** HTML, CSS, Bootstrap e JavaScript.
- **Back-end:** Python, Flask, Jinja2, Flask-WTF, SQLAlchemy (SQLite) e python-dotenv.

---

### Organização dos Arquivos

```
entrelinhas/
├── app.py              # Cria o app Flask, configura log e banco, e define as rotas
├── models.py           # Tabelas do banco: Mensagem, Promocao e Encomenda
├── forms.py            # Formulários: ContatoForm e EncomendaForm
├── requirements.txt    # Bibliotecas Python necessárias
├── .env.example        # Modelo do arquivo .env (copie para .env)
├── templates/          # Páginas HTML (Jinja2)
│   ├── base.html       # Layout comum: menu, rodapé, avisos (flash), CSS e JS
│   ├── _macros.html    # Macro que desenha um campo de formulário com seus erros
│   └── index.html, sobre.html, servicos.html, promocoes.html, endereco.html, contato.html, encomenda.html
├── static/             # Arquivos estáticos
│   ├── css/
│   ├── js/
│   └── assets/
├── instance/entrelinhas.db  # Banco SQLite (criado automaticamente ao rodar)
└── logs/app.log        # Registro de acessos e erros (criado ao rodar)
```

---

### Como Executar

```bash
python -m venv .venv
.venv\Scriptsctivate          # Windows  (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env           # Linux/Mac: cp .env.example .env
flask run --debug
```

Depois acesse http://127.0.0.1:5000 no navegador.
