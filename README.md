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

### Divisão de tarefas

| Integrante | Contribuição na implementação |
| :--------- | :---------------------------- |
| Davis Esmael | Estrutura inicial das páginas HTML, CSS e Bootstrap e interatividade inicial em `js/script.js`; implementação do catálogo de livros paginado (10 itens por página), carrinho de compras na sessão com ajuste de quantidade e finalização de pedidos, CRUD de livros e cards de resumo/seções no painel administrativo (`models.py`, `forms.py`, `app.py`, templates e estilos); atualização final do `README.md` |
| João Pedro Souza | Status de funcionamento da loja e melhorias no formulário de contato; conversão da aplicação para Flask, Jinja2, SQLAlchemy e Flask-WTF (etapas 1 a 3), templates iniciais, configuração de ambiente e estruturação da documentação |
| João Victor Amaral | Sem commits registrados diretamente na `main` (ajustar caso tenha atuado em revisão, testes ou apoio fora do histórico do Git) |
| Pedro de Araujo Salgado Lopes | Proposta de identidade visual alternativa e ajustes em templates, `css/style.css`, `js/script.js` e `README.md` |
| Rafael Lucio Carvalho | Segurança de sessão (`SECRET_KEY` obrigatória, cookies `HttpOnly`, `SameSite=Lax`, `Secure` via `COOKIE_SECURE` e expiração de 2 horas), paginação de 20 itens e atualização de status das encomendas no painel administrativo, CRUD completo de promoções com proteção CSRF, rotação de logs (`logs/app.log`) e rota `/health`, e sincronização do `README.md` |

---

## Tema

Aplicação Web de uma livraria fictícia chamada **Livraria Entrelinhas**, uma loja de bairro voltada para a venda de livros e para um espaço de leitura e convivência.

O site do Trabalho 1 (HTML, CSS e JavaScript estáticos) foi transformado em uma aplicação Flask com persistência de dados: as promoções e os livros à venda são lidos de um banco de dados, os visitantes podem enviar mensagens, encomendar livros e montar/finalizar um carrinho de compras, e a equipe da livraria consulta e gerencia tudo em uma área restrita, com cards de resumo, paginação, status de encomenda, pedidos e CRUD de promoções e livros.

### Tecnologias

- **Front-end:** HTML, CSS, Bootstrap 5 e JavaScript.
- **Back-end:** Python 3, Flask, Jinja2, Flask-WTF, Flask-SQLAlchemy (SQLite) e python-dotenv.
- **Hospedagem:** PythonAnywhere.

### Requisitos do trabalho

| Requisito          | Onde está |
| :----------------- | :-------- |
| 5 rotas, no mínimo | 24 rotas em `app.py`: `/`, `/sobre`, `/servicos`, `/promocoes`, `/endereco`, `/contato`, `/encomenda`, `/catalogo`, `/carrinho`, `/carrinho/adicionar/<id>`, `/carrinho/atualizar/<id>`, `/carrinho/remover/<id>`, `/carrinho/finalizar`, `/health`, `/admin/login`, `/admin`, `/admin/sair`, `/admin/livro/novo`, `/admin/livro/<id>/editar`, `/admin/livro/<id>/excluir`, `/admin/encomenda/<id>/status`, `/admin/promocao/nova`, `/admin/promocao/<id>/editar`, `/admin/promocao/<id>/excluir` |
| 3 models, no mínimo | `Mensagem`, `Promocao`, `Encomenda`, `Livro`, `Pedido` e `ItemPedido` em `models.py` |
| 2 forms, no mínimo | `ContatoForm`, `EncomendaForm`, `LoginForm`, `StatusEncomendaForm`, `PromocaoForm`, `LivroForm`, `CarrinhoQuantidadeForm` e `FinalizarPedidoForm` em `forms.py` |
| Log para debug | `logs/app.log` com rotação (1 MB e 5 cópias) e saída no terminal, configurado em `app.py` |
| Variáveis de ambiente | `.env`, lido com python-dotenv (modelo em `.env.example`); `SECRET_KEY` obrigatória, `ADMIN_SENHA` e `COOKIE_SECURE` opcional |

---

## Organização da aplicação

```
entrelinhas/
├── app.py                  # Ponto de entrada: configuração, log, banco, rotas e erros
├── models.py               # Models do SQLAlchemy (tabelas do banco)
├── forms.py                # Formulários do Flask-WTF (campos e validações)
├── requirements.txt        # Bibliotecas Python necessárias
├── .env.example            # Modelo do arquivo .env com as variáveis de ambiente
├── .gitignore              # Arquivos que não vão para o GitHub (.env, banco, logs)
├── templates/              # Páginas HTML com Jinja2
│   ├── base.html           # Layout comum a todas as páginas
│   ├── _macros.html        # Macro campo(): desenha um campo de formulário com erros
│   ├── index.html          # Página inicial
│   ├── sobre.html          # História e missão da livraria
│   ├── servicos.html       # Serviços oferecidos
│   ├── catalogo.html       # Catálogo de vendas de livros (10 itens por página)
│   ├── carrinho.html       # Carrinho de compras e finalização de pedido
│   ├── promocoes.html      # Promoções (vindas do banco)
│   ├── endereco.html       # Endereço, horários e mapa
│   ├── contato.html        # Formulário de contato
│   ├── encomenda.html      # Formulário de encomenda de livros
│   ├── admin_login.html    # Login da área restrita
│   ├── admin.html          # Painel com cards de resumo, livros, promoções, pedidos, encomendas e mensagens
│   ├── livro_form.html     # Formulário de criação e edição de livro
│   ├── promocao_form.html  # Formulário de criação e edição de promoção
│   └── erro.html           # Página de erro (404 e 500)
├── static/                 # Arquivos servidos diretamente ao navegador
│   ├── css/style.css       # Estilos do site
│   ├── js/script.js        # Status "aberto/fechado", contador/rascunho do contato e feedback do carrinho
│   └── assets/             # Imagens
├── instance/               # Criada ao rodar: guarda o banco entrelinhas.db
└── logs/                   # Criada ao rodar: guarda o app.log
```

### `app.py`

Dividido em seções numeradas e comentadas:

1. **Configuração:** carrega o `.env` (`SECRET_KEY` obrigatória, `ADMIN_SENHA`, `DATABASE_URL` e `COOKIE_SECURE` opcional), ajusta o cookie de sessão (`HttpOnly`, `SameSite=Lax`, `Secure` apenas com `COOKIE_SECURE=1` e expiração de 2 horas) e liga o banco ao app.
2. **Log:** grava em `logs/app.log` com rotação (1 MB e 5 cópias) e no terminal. Toda requisição é registrada (`GET /sobre -> 200`), além de envios de formulário, erros de validação, tentativas de login e erros do servidor.
3. **Banco de dados:** cria as tabelas na primeira execução (`db.create_all()`) e cadastra as promoções iniciais (e, na seção de extensão do catálogo, cria as tabelas novas e cadastra os livros iniciais quando vazios).
4. **Rotas do site:** uma função por página. `/contato` e `/encomenda` aceitam `GET` (mostrar o formulário) e `POST` (validar e salvar no banco). `/catalogo` exibe 10 livros por página com paginação, e `/carrinho` (com adicionar, atualizar quantidade, remover e finalizar) gerencia os itens na sessão e grava o pedido no banco. `/health` responde 200 com JSON de situação, sem login.
5. **Área administrativa:** login com senha e renovação da sessão, cards de resumo com os totais de cada seção, painel paginado (10 livros por página e 20 itens por página nas demais seções), atualização do status da encomenda, consulta de pedidos do carrinho, criação, edição e exclusão de promoções e livros e logout. O decorator `login_obrigatorio` protege o painel e as ações.
6. **Páginas de erro:** tratamento dos erros 404 e 500.

### `models.py`

| Model        | Tabela guarda                                                  | Usado em |
| :----------- | :------------------------------------------------------------- | :------- |
| `Mensagem`   | Nome, e-mail, assunto, texto e data da mensagem                | `/contato` (grava) e `/admin` (lista) |
| `Promocao`   | Título, selo, descrição, validade e se está ativa              | `/promocoes` (lista as ativas) e `/admin` (cria, edita e exclui) |
| `Encomenda`  | Cliente, livro, autor, observações, status e data              | `/encomenda` (grava) e `/admin` (lista e atualiza o status) |
| `Livro`      | Nome, preço, imagem e data de cadastro                         | `/catalogo` (lista paginado), `/carrinho` e `/admin` (cria, edita e exclui) |
| `Pedido`     | Nome e e-mail do cliente, valor total, status e data           | `/carrinho/finalizar` (grava) e `/admin` (lista) |
| `ItemPedido` | Vínculo com `Pedido` e `Livro`, quantidade e preço unitário    | `/carrinho/finalizar` (grava) e `/admin` (exibe os itens de cada pedido) |

### `forms.py`

| Form                   | Campos | Validações |
| :--------------------- | :----- | :--------- |
| `ContatoForm`          | nome, e-mail, assunto, mensagem | Obrigatórios, e-mail válido, tamanho máximo |
| `EncomendaForm`        | nome, e-mail, telefone, título do livro, autor, observações | Nome, e-mail e título obrigatórios; demais opcionais |
| `LoginForm`            | senha | Obrigatória |
| `StatusEncomendaForm`  | encomenda e status | Status entre pendente, pronta e entregue |
| `PromocaoForm`         | título, selo, descrição, validade e ativação | Campos obrigatórios, tamanho máximo |
| `LivroForm`            | nome, preço e imagem | Nome e preço obrigatórios (preço > 0); imagem opcional com fallback |
| `CarrinhoQuantidadeForm` | quantidade | Inteiro obrigatório entre 0 e 99 |
| `FinalizarPedidoForm`  | nome e e-mail do cliente | Obrigatórios, e-mail válido, tamanho máximo |

Todos os formulários têm proteção CSRF (campo escondido gerado por `form.hidden_tag()`).

---

## Guia do usuário

### Visitante

- **Navegação:** o menu no topo leva a todas as páginas. Em **Explorar** ficam Serviços & Café, Promoções do Mês, Encomendas e Venda de Livros. O link **Carrinho** mostra a quantidade atual de livros no carrinho. No celular, o menu abre pelo botão ☰.
- **Status da loja:** na página inicial e em Endereço aparece se a loja está aberta ou fechada no momento, e quando abre de novo.
- **Venda de livros e carrinho:** em **Explorar → Venda de Livros** (ou pelo link **Ver Livros à Venda →** no card *Venda de Livros* em Serviços), veja até 10 livros por página com imagem, nome e preço, use a paginação quando passar de 10 itens e clique em **Adicionar ao Carrinho**. Em **Carrinho**, altere quantidades, remova itens ou preencha nome e e-mail para finalizar o pedido.
- **Promoções:** a página Promoções do Mês mostra as ofertas ativas cadastradas no banco.
- **Enviar uma mensagem:** em **Contato**, preencha nome, e-mail, assunto e mensagem e clique em **Enviar Mensagem**. Um contador mostra quantos caracteres ainda cabem. Se você sair da página antes de enviar, o texto fica salvo como rascunho no navegador. Ao enviar, aparece uma confirmação verde; se algum campo estiver errado, ele fica vermelho com a explicação logo abaixo.
- **Encomendar um livro:** em **Explorar → Encomendas** (ou pelos links "Fazer Encomenda"), informe seus dados e o título do livro. Telefone, autor e observações são opcionais.

### Equipe da livraria

1. Clique em **Área restrita**, no rodapé de qualquer página (ou acesse `/admin`).
2. Digite a senha definida em `ADMIN_SENHA` no arquivo `.env`.
3. No topo do painel, os cards resumem os totais de livros, promoções (e ativas), pedidos do carrinho, encomendas e mensagens.
4. O painel lista livros, promoções, pedidos do carrinho, encomendas e mensagens recebidas, das mais recentes para as mais antigas, com paginação (10 livros por página e 20 itens por página nas demais seções paginadas).
5. Nos livros, use **Novo livro**, **Editar** ou **Excluir** para gerenciar o catálogo exibido na página de vendas; na encomenda, escolha o novo status e clique em **Atualizar**; nas promoções, use **Nova promoção**, **Editar** ou **Excluir** para gerenciar o que aparece no site; e acompanhe os pedidos finalizados pelo carrinho.
6. Clique em **Sair da área restrita** ao terminar.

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
   git clone [https://github.com/Davis-UFF/entrelinhas.git](https://github.com/Davis-UFF/entrelinhas.git)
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