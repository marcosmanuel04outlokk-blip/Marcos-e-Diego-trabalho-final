# Guião de apresentação (5–8 minutos) – SmartCanteen

Este guião serve para apresentar ao professor o projeto **SmartCanteen – Sistema de Gestão de Refeições Universitárias**.

---

## 1) Contexto e objetivo (30–45s)

> “O SmartCanteen é um sistema para gerir refeições universitárias. O objetivo foi aplicar a modelação de dados, normalização, implementação de uma base de dados relacional e desenvolver uma aplicação gráfica que interage com a base de dados.”

**Requisitos cumpridos**:
- Gestão de estudantes/funcionários;
- Gestão de refeições;
- Carregamentos de saldo;
- Compras com regras de negócio;
- Relatórios/estatísticas.

---

## 2) Tecnologias e arquitetura (45–60s)

> “Usei **Python** com **Tkinter** para a interface e **SQLite** como base de dados relacional. A aplicação está organizada em camadas: a camada de dados (db), a camada de serviços (regras de negócio e SQL) e a camada de interface.”

**Estrutura**:
- `sql/init.sql`: cria tabelas, views e dados de exemplo;
- `src/db.py`: ligação e inicialização;
- `src/services.py`: CRUD + regras + relatórios;
- `src/app.py`: interface gráfica;
- `main.py`: entrada.

---

## 3) Modelação e normalização (60–90s)

> “Modelei as entidades principais: Utilizador, Refeição, Carregamento e Compra. Para cumprir o controlo de disponibilidade diária, usei uma tabela de stock diário (por refeição e por data). Isto permite garantir que a quantidade disponível é reiniciada por dia e é controlada por transação.”

**Entidades principais**:
- **utilizador**: guarda estudantes e funcionários; estudantes têm saldo.
- **refeicao**: nome, categoria, preço e quantidade diária.
- **carregamento**: histórico de carregamentos.
- **compra**: histórico de compras.
- **stock_diario**: stock por refeição e por dia (para a regra de disponibilidade diária).

> “A normalização foi mantida ao separar movimentos (carregamentos/compras) em tabelas próprias, evitando redundância e garantindo integridade com chaves estrangeiras.”

---

## 4) Demonstração funcional (2–3 min)

### 4.1 Login do funcionário
> “Para cumprir a autenticação do gestor, existe um login. Por defeito há um utilizador `admin/admin`.”

### 4.2 Gestão de estudantes
> “No separador Estudantes consigo criar, editar e remover. Cada estudante tem saldo, que é atualizado por carregamentos e compras.”

### 4.3 Gestão de refeições
> “No separador Refeições faço CRUD. Cada refeição tem categoria, preço e quantidade diária.”

### 4.4 Carregamento de saldo
> “Aqui o funcionário regista um carregamento. O sistema cria o registo na tabela `carregamento` e atualiza automaticamente o saldo do estudante.”

### 4.5 Compra com regras de negócio
> “Na compra, o sistema valida duas regras:
1) o estudante precisa de saldo suficiente;
2) a refeição precisa de stock diário disponível.
Se passar, a compra é registada, o saldo diminui e o stock diário é reduzido.”

**Mostra também erros**:
- compra com saldo insuficiente;
- compra com stock esgotado (definindo quantidade diária baixa para demonstrar).

---

## 5) Relatórios (60–90s)

> “No separador Relatórios, a aplicação executa consultas SQL que devolvem estatísticas pedidas no enunciado.”

Demonstra:
- **Refeições mais vendidas** (agregação por refeição);
- **Total de compras por estudante**;
- **Vendas por categoria**;
- **Movimentos diários** (carregamentos e compras por data).

> “Estes relatórios ajudam a gestão a ver padrões de consumo e movimentos do dia.”

---

## 6) Conclusão e melhorias futuras (30–45s)

> “O projeto cumpre os requisitos: BD relacional, interface gráfica, regras de negócio e relatórios. A estrutura do código está organizada para ser fácil manter.”

Melhorias futuras:
- exportar relatórios para CSV/PDF;
- permissões por funcionário;
- filtros/pesquisa na interface;
- logs de auditoria.

---

## 7) Checklist rápido para a apresentação

1. Login `admin/admin`.
2. Criar 1 estudante.
3. Criar 1 refeição com quantidade diária = 2.
4. Carregar saldo.
5. Comprar 2 vezes (sucesso).
6. Tentar 3ª compra (stock esgotado).
7. Mostrar relatório “Refeições mais vendidas” e “Movimentos diários”.
