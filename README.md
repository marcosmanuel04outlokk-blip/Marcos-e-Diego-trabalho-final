# SmartCanteen – Sistema de Gestão de Refeições Universitárias

Trabalho Prático Final de **Base de Dados** (EISC – 2º Ano – 1º Sem. – 2025/2026).

## Introdução
O SmartCanteen é um sistema de informação para gestão de refeições universitárias. O projeto integra uma base de dados relacional (SQLite) e uma aplicação gráfica (Tkinter) para gerir estudantes, funcionários, refeições, carregamentos de saldo, compras e relatórios.

## Objetivos do Projeto
- Desenvolver um sistema funcional para gestão de refeições universitárias.
- Registar e gerir estudantes e funcionários.
- Gerir refeições com categoria, preço e quantidade diária.
- Registar carregamentos de saldo.
- Registar compras, garantindo regras de negócio (saldo suficiente e stock diário disponível).
- Gerar relatórios e estatísticas de utilização.

## Tecnologias
- Python 3
- SQLite (base de dados relacional)
- Tkinter (interface gráfica)

## Como executar
1. Abrir um terminal na pasta do projeto.
2. Executar:

```bash
python main.py
```

Na primeira execução, é criada automaticamente a base de dados `database.db` a partir de `sql/init.sql`.

### Login (funcionário gestor)
Por defeito, existe um funcionário criado:
- **username:** admin
- **password:** admin

## Modelo de Base de Dados
Principais entidades:
- **utilizador**: estudantes e funcionários (com saldo e/ou credenciais).
- **refeicao**: refeições com categoria, preço e quantidade diária.
- **stock_diario**: stock por refeição e por dia (controla disponibilidade diária).
- **carregamento**: movimentos de carregamento de saldo.
- **compra**: compras efetuadas pelos estudantes.

O script de criação e dados de exemplo está em `sql/init.sql`.

## Funcionalidades Implementadas
### 1) Gestão de Utilizadores (Estudantes)
- Criar, editar e remover estudantes.
- Consulta da lista de estudantes e saldo.

### 2) Autenticação de Funcionário
- Login com username/password.

### 3) Gestão de Refeições
- Criar, editar e remover refeições.
- Controlo de stock diário via tabela `stock_diario`.

### 4) Carregamentos de Saldo
- Funcionário regista carregamento para um estudante.
- Saldo do estudante é atualizado automaticamente.

### 5) Compras de Refeições
- Compra valida:
  - saldo do estudante;
  - stock disponível no dia.
- Regista compra, atualiza saldo e reduz stock diário.

### 6) Relatórios
No separador "Relatórios":
- Refeições mais vendidas.
- Total de compras por estudante.
- Vendas por categoria.
- Movimentos diários (carregamentos e compras).

## Estrutura do Código
- `main.py`: ponto de entrada (executa a aplicação).
- `src/db.py`: ligação e inicialização da base de dados.
- `src/services.py`: regras de negócio e operações CRUD.
- `src/app.py`: interface gráfica (Tkinter) e interação com o utilizador.
- `sql/init.sql`: criação das tabelas, views e dados de exemplo.

## Melhorias Futuras
- Criar e gerir múltiplos funcionários com permissões diferentes.
- Exportação de relatórios (CSV/PDF).
- Melhorias de UX (validações mais ricas, pesquisa, filtros).
- Registo de auditoria para operações críticas.

## Referências
- Documentação oficial do SQLite
- Documentação do Tkinter
