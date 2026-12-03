# Entrelinhas

**Universidade Federal Fluminense**  
**Disciplina:** Programação Web  
**Professor:** Prof. José Viterbo Filho

---

**Aplicação no ar:** https://jpegpython.pythonanywhere.com/ 

**Código-fonte:** https://github.com/Davis-UFF/entrelinhas

### Componentes

| Integrante                   
| :--------------------------- 
| Davis Esmael                               
| João Pedro Souza             
| João Victor Amaral          
| Pedro de Araujo Salgado Lopes 
| Rafael Lucio Carvalho        

---

## Tema

Aplicação Web de uma livraria fictícia chamada **Livraria Entrelinhas**, uma loja de bairro voltada para a venda de livros e para um espaço de leitura e convivência.

O site do Trabalho 1 (HTML, CSS e JavaScript estáticos) foi transformado em uma aplicação Flask com persistência de dados: as promoções são lidas de um banco de dados, os visitantes podem enviar mensagens e encomendar livros, e a equipe da livraria consulta e gerencia tudo em uma área restrita, com paginação, status de encomenda e CRUD de promoções.

### Tecnologias

- **Front-end:** HTML, CSS, Bootstrap 5 e JavaScript.
- **Back-end:** Python 3, Flask, Jinja2, Flask-WTF, Flask-SQLAlchemy (SQLite) e python-dotenv.
- **Hospedagem:** PythonAnywhere.

### Requisitos do trabalho

| Requisito          | Onde está |
| :----------------- | :-------- |
| 5 rotas, no mínimo | 15 rotas em `app.py`: `/`, `/sobre`, `/servicos`, `/promocoes`, `/endereco`, `/contato`, `/encomenda`, `/health`, `/admin/login`, `/admin`, `/admin/sair`, `/admin/encomenda/<id>/status`, `/admin/promocao/nova`, `/admin/promocao/<id>/editar`, `/admin/promocao/<id>/excluir` |
| 3 models, no mínimo | `Mensagem`, `Promocao` e `Encomenda` em `models.py` |
| 2 forms, no mínimo | `ContatoForm`, `EncomendaForm`, `LoginForm`, `StatusEncomendaForm` e `PromocaoForm` em `forms.py` |
| Log para debug | `logs/app.log` com rotação (1 MB e 5 cópias) e saída no terminal, configurado em `app.py` |
| Variáveis de ambiente | `.env`, lido com python-dotenv (modelo em `.env.example`); `SECRET_KEY` obrigatória, `ADMIN_SENHA` e `COOKIE_SECURE` opcional |

---

## Organização da aplicação

```
entrelinhas/
├── app.py                # Ponto de entrada: configuração, log, banco, rotas e erros
├── models.py             # Models do SQLAlchemy (tabelas do banco)
├── forms.py              # Formulários do Flask-WTF (campos e validações)
├── requirements.txt      # Bibliotecas Python necessárias
├── .env.example          # Modelo do arquivo .env com as variáveis de ambiente
├── .gitignore            # Arquivos que não vão para o GitHub (.env, banco, logs)
├── templates/            # Páginas HTML com Jinja2
│   ├── base.html         # Layout comum a todas as páginas
│   ├── _macros.html      # Macro campo(): desenha um campo de formulário com erros
│   ├── index.html        # Página inicial
│   ├── sobre.html        # História e missão da livraria
│   ├── servicos.html     # Serviços oferecidos
│   ├── promocoes.html    # Promoções (vindas do banco)
│   ├── endereco.html     # Endereço, horários e mapa
│   ├── contato.html      # Formulário de contato
│   ├── encomenda.html    # Formulário de encomenda de livros
│   ├── admin_login.html  # Login da área restrita
│   ├── admin.html        # Painel com promoções, encomendas e mensagens
│   ├── promocao_form.html # Formulário de criação e edição de promoção
│   └── erro.html         # Página de erro (404 e 500)
├── static/               # Arquivos servidos diretamente ao navegador
│   ├── css/style.css     # Estilos do site
│   ├── js/script.js      # Status "aberto/fechado" e contador/rascunho do contato
│   └── assets/           # Imagens
├── instance/             # Criada ao rodar: guarda o banco entrelinhas.db
└── logs/                 # Criada ao rodar: guarda o app.log
```

### `app.py`

Dividido em seções numeradas e comentadas:

1. **Configuração:** carrega o `.env` (`SECRET_KEY` obrigatória, `ADMIN_SENHA`, `DATABASE_URL` e `COOKIE_SECURE` opcional), ajusta o cookie de sessão (`HttpOnly`, `SameSite=Lax`, `Secure` apenas com `COOKIE_SECURE=1` e expiração de 2 horas) e liga o banco ao app.
2. **Log:** grava em `logs/app.log` com rotação (1 MB e 5 cópias) e no terminal. Toda requisição é registrada (`GET /sobre -> 200`), além de envios de formulário, erros de validação, tentativas de login e erros do servidor.
3. **Banco de dados:** cria as tabelas na primeira execução (`db.create_all()`) e cadastra as promoções iniciais.
4. **Rotas do site:** uma função por página. `/contato` e `/encomenda` aceitam `GET` (mostrar o formulário) e `POST` (validar e salvar no banco). `/health` responde 200 com JSON de situação, sem login.
5. **Área administrativa:** login com senha e renovação da sessão, painel paginado (20 itens por página), atualização do status da encomenda, criação, edição e exclusão de promoções e logout. O decorator `login_obrigatorio` protege o painel e as ações.
6. **Páginas de erro:** tratamento dos erros 404 e 500.

### `models.py`

| Model      | Tabela guarda                                   | Usado em |
| :--------- | :---------------------------------------------- | :------- |
| `Mensagem` | Nome, e-mail, assunto, texto e data da mensagem | `/contato` (grava) e `/admin` (lista) |
| `Promocao` | Título, selo, descrição, validade e se está ativa | `/promocoes` (lista as ativas) e `/admin` (cria, edita e exclui) |
| `Encomenda`| Cliente, livro, autor, observações, status e data | `/encomenda` (grava) e `/admin` (lista e atualiza o status) |

### `forms.py`

| Form            | Campos | Validações |
| :-------------- | :----- | :--------- |
| `ContatoForm`   | nome, e-mail, assunto, mensagem | Obrigatórios, e-mail válido, tamanho máximo |
| `EncomendaForm` | nome, e-mail, telefone, título do livro, autor, observações | Nome, e-mail e título obrigatórios; demais opcionais |
| `LoginForm`     | senha | Obrigatória |
| `StatusEncomendaForm` | encomenda e status | Status entre pendente, pronta e entregue |
| `PromocaoForm`  | título, selo, descrição, validade e ativação | Campos obrigatórios, tamanho máximo |

Todos os formulários têm proteção CSRF (campo escondido gerado por `form.hidden_tag()`).

---

## Guia do usuário

### Visitante

- **Navegação:** o menu no topo leva a todas as páginas. Em **Explorar** ficam Serviços & Café, Promoções do Mês e Encomendas. No celular, o menu abre pelo botão ☰.
- **Status da loja:** na página inicial e em Endereço aparece se a loja está aberta ou fechada no momento, e quando abre de novo.
- **Promoções:** a página Promoções do Mês mostra as ofertas ativas cadastradas no banco.
- **Enviar uma mensagem:** em **Contato**, preencha nome, e-mail, assunto e mensagem e clique em **Enviar Mensagem**. Um contador mostra quantos caracteres ainda cabem. Se você sair da página antes de enviar, o texto fica salvo como rascunho no navegador. Ao enviar, aparece uma confirmação verde; se algum campo estiver errado, ele fica vermelho com a explicação logo abaixo.
- **Encomendar um livro:** em **Explorar → Encomendas** (ou pelos links "Fazer Encomenda"), informe seus dados e o título do livro. Telefone, autor e observações são opcionais.

### Equipe da livraria

1. Clique em **Área restrita**, no rodapé de qualquer página (ou acesse `/admin`).
2. Digite a senha definida em `ADMIN_SENHA` no arquivo `.env`.
3. O painel lista promoções, encomendas e mensagens recebidas, das mais recentes para as mais antigas, com paginação de 20 itens por página.
4. Na encomenda, escolha o novo status e clique em **Atualizar**; nas promoções, use **Nova promoção**, **Editar** ou **Excluir** para gerenciar o que aparece no site.
5. Clique em **Sair da área restrita** ao terminar.

---

## Como executar localmente

```bash
python -m venv .venv
.venv\Scripts\activate             # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env             # Linux/Mac: cp .env.example .env
```

Abra o `.env` e defina `SECRET_KEY` (obrigatória; sem ela a aplicação não inicia) e `ADMIN_SENHA`. Depois:

```bash
flask run --debug
```

Acesse http://127.0.0.1:5000. O banco (`instance/entrelinhas.db`) e o log (`logs/app.log`) são criados automaticamente.

---

## Como publicar no PythonAnywhere

1. Em **Consoles → Bash**, clone o repositório e crie o ambiente virtual:
   ```bash
   git clone https://github.com/Davis-UFF/entrelinhas.git
   cd entrelinhas
   python3.11 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   nano .env          # defina SECRET_KEY e ADMIN_SENHA
   # adicione COOKIE_SECURE=1, pois o PythonAnywhere usa https
   ```
2. Em **Web → Add a new web app**, escolha **Manual configuration** e **Python 3.11**.
3. Na mesma página, em **Virtualenv**, informe `/home/SEU_USUARIO/entrelinhas/.venv`.
4. Clique no arquivo **WSGI configuration file**, apague o conteúdo e deixe só:
   ```python
   import sys
   sys.path.insert(0, "/home/SEU_USUARIO/entrelinhas")

   from app import app as application
   ```
5. Em **Static files**, adicione URL `/static/` apontando para `/home/SEU_USUARIO/entrelinhas/static`.
6. Clique em **Reload**. O site fica em `https://SEU_USUARIO.pythonanywhere.com`.

Para atualizar depois de novos commits: `cd entrelinhas && git pull` no console e **Reload** na aba Web. Se algo der errado, consulte `logs/app.log` e o **Error log** da aba Web.
