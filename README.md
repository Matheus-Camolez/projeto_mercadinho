# 🛒 Sistema de Controle de Estoque e Vendas para Mercadinho

Sistema web desenvolvido para auxiliar no gerenciamento de produtos, movimentações de estoque e vendas de pequenos estabelecimentos comerciais.

**Autores:** Matheus Augusto Camolez de Oliveira e Silmari Garcia

**Repositórios:**
- [SilmariG/sistema-estoque-mercadinho](https://github.com/SilmariG/sistema-estoque-mercadinho)
- [Matheus-Camolez/projeto_mercadinho](https://github.com/Matheus-Camolez/projeto_mercadinho)

**Sistema publicado:** [Acessar aplicação](https://sistema-estoque-mercadinho-production.up.railway.app)

---

## 1. Visão geral do projeto

O Sistema de Controle de Estoque e Vendas para Mercadinho é uma aplicação web full-stack desenvolvida para apoiar a administração de pequenos comércios.

A aplicação utiliza um banco de dados relacional MySQL, acessado por meio de uma API REST desenvolvida em Python com Flask. A interface web permite cadastrar e consultar informações, acompanhar movimentações de estoque e gerenciar operações relacionadas às vendas.

O sistema busca facilitar o controle das atividades cotidianas do estabelecimento, centralizando informações sobre produtos, fornecedores, entradas, lotes, vendas, clientes, dívidas e pagamentos.

## 2. Funcionalidades

O sistema está organizado nos seguintes módulos:

### 2.1 Produtos e categorias
- Cadastro de produtos.
- Consulta dos produtos cadastrados.
- Edição dos dados dos produtos.
- Inativação de produtos.
- Organização dos produtos por categorias.
- Cadastro e exclusão de categorias, respeitando os vínculos existentes.

### 2.2 Entradas de mercadorias
- Registro de entradas de produtos.
- Identificação do fornecedor.
- Registro da data da entrada.
- Cadastro dos itens recebidos, com quantidade e preço de compra.

### 2.3 Lotes e validade
- Cadastro de lotes vinculados às entradas.
- Registro do número do lote e da data de validade.
- Controle das quantidades disponíveis por lote.
- Atualização do estoque dos produtos conforme os lotes registrados.

### 2.4 Saídas e vendas
- Registro de vendas.
- Associação de produtos às vendas.
- Registro das quantidades e dos preços de venda.
- Controle da baixa de estoque por lote.

### 2.5 Alertas de estoque e validade
- Identificação de produtos com estoque abaixo do mínimo.
- Identificação de lotes próximos do vencimento.
- Identificação de lotes vencidos que ainda possuem estoque.

### 2.6 Clientes
- Cadastro de clientes.
- Consulta dos clientes cadastrados.
- Edição dos dados.
- Inativação de clientes.

### 2.7 Dívidas (fiado)
- Registro de dívidas vinculadas às vendas.
- Controle do valor e das datas de compra e vencimento.
- Acompanhamento do valor total pago e do saldo restante.
- Atualização da situação da dívida conforme os pagamentos registrados.
- Identificação de dívidas pendentes, parcialmente pagas e totalmente quitadas.
- Edição e inativação de registros, respeitando os pagamentos associados.

### 2.8 Pagamentos
- Registro de pagamentos vinculados às dívidas.
- Consulta dos pagamentos registrados.
- Edição de informações dos pagamentos.
- Registro da data, do valor e da forma de pagamento.
- Controle de pagamentos parciais e totais das dívidas.

## 3. Tecnologias utilizadas

| Camada | Tecnologias |
|---|---|
| Backend | Python 3, Flask e Flask-CORS |
| Acesso ao banco | PyMySQL |
| Variáveis de ambiente | python-dotenv |
| Frontend | HTML5, CSS3 e JavaScript |
| Banco de dados | MySQL |
| Versionamento | Git e GitHub |
| Hospedagem | Railway |

## 4. Estrutura do repositório

```text
sistema-estoque-mercadinho/
│
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── schema.sql
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── .env
├── .gitignore
└── README.md
```

**Descrição dos principais arquivos:**

- `backend/app.py`: implementação do servidor Flask e das rotas da API REST.
- `backend/requirements.txt`: dependências necessárias para executar o backend.
- `backend/schema.sql`: script SQL para criação e configuração do banco de dados.
- `frontend/index.html`: estrutura da interface do sistema.
- `frontend/style.css`: estilos e organização visual da aplicação.
- `frontend/script.js`: funcionalidades da interface e comunicação com a API.
- `.env`: configurações de conexão com o banco de dados.
- `.gitignore`: arquivos e diretórios que não devem ser enviados ao GitHub.

## 5. Pré-requisitos

Antes de executar o projeto, é necessário ter instalado:

- Python 3.
- MySQL Server.
- Git.
- Um navegador web atualizado.

Também é recomendado utilizar o MySQL Workbench para facilitar a administração do banco de dados.

## 6. Como executar o projeto

### Passo 1 — Clonar o repositório

No terminal, execute:

```bash
git clone https://github.com/SilmariG/sistema-estoque-mercadinho.git
```

Entre na pasta do projeto:

```bash
cd sistema-estoque-mercadinho
```

### Passo 2 — Configurar o banco de dados

1. Inicie o MySQL Server.
2. Abra o MySQL Workbench ou outro cliente MySQL.
3. Localize o arquivo `backend/schema.sql`.
4. Execute o script SQL para criar e configurar o banco de dados.

O banco de dados utilizado pela aplicação possui o nome `mydb`.

**Importante:** a estrutura do banco deve estar criada antes de iniciar o backend.

### Passo 3 — Configurar as variáveis de ambiente

Na raiz do projeto, crie um arquivo chamado `.env`.

Adicione as configurações de conexão com o MySQL:

```env
DB_HOST=localhost
DB_USER=seu_usuario_mysql
DB_PASSWORD=sua_senha_mysql
DB_NAME=mydb
PORT=5000
```

Substitua `seu_usuario_mysql` e `sua_senha_mysql` pelas credenciais configuradas no seu ambiente.

Não compartilhe o arquivo `.env` nem envie suas senhas para o repositório público.

### Passo 4 — Configurar o ambiente Python

Crie um ambiente virtual na raiz do projeto:

**macOS e Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows — CMD:**

```bash
python -m venv venv
venv\Scripts\activate.bat
```

**Windows — PowerShell:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Passo 5 — Instalar as dependências

Com o ambiente virtual ativado, execute:

```bash
pip install -r backend/requirements.txt
```

### Passo 6 — Iniciar o backend

Na raiz do projeto, execute:

**macOS e Linux:**

```bash
python3 backend/app.py
```

**Windows:**

```bash
python backend/app.py
```

A API será executada localmente, utilizando a porta 5000.

Endereço da API:

```text
http://127.0.0.1:5000
```

### Passo 7 — Acessar o frontend

Com o backend em execução:

1. Abra a pasta `frontend/`.
2. Abra o arquivo `index.html` em um navegador.
3. Utilize as abas da interface para acessar os módulos do sistema.

O backend precisa permanecer em execução enquanto a aplicação estiver sendo utilizada.

## 7. Banco de dados

O projeto utiliza o MySQL como sistema gerenciador de banco de dados.

O banco `mydb` armazena as informações utilizadas pela aplicação, organizadas em tabelas relacionadas aos módulos de produtos, categorias, fornecedores, entradas, itens de entrada, lotes, saídas, itens de saída, clientes, dívidas e pagamentos.

A comunicação entre a interface e o banco de dados é realizada pelo backend Flask, por meio de requisições à API REST.

## 8. Implantação

A aplicação possui uma versão hospedada na plataforma Railway.

O serviço permite acessar o sistema por meio do seguinte endereço:

https://sistema-estoque-mercadinho-production.up.railway.app

A aplicação utiliza a infraestrutura de hospedagem e as configurações de ambiente disponibilizadas pela plataforma para executar o backend e acessar o banco de dados.

## 9. Considerações finais

O sistema foi desenvolvido com o objetivo de oferecer uma solução de gerenciamento para pequenos estabelecimentos comerciais, reunindo funcionalidades de controle de produtos, movimentações de estoque, vendas, clientes, dívidas e pagamentos em uma única aplicação.

O projeto utiliza tecnologias de desenvolvimento web e banco de dados relacional, permitindo a integração entre interface, lógica de aplicação e persistência das informações.
