# Modelo de Dados (EA/MR)

## Modelo Entidade–Associação (descrição)
- **Utilizador** (id, tipo, nome, numero, curso_departamento, email, saldo, username, password_hash)
  - `tipo` ∈ {estudante, funcionario}
  - Para estudantes usa-se `saldo`; para funcionários usa-se `username/password_hash`.

- **Refeicao** (id, nome, categoria, preco, quantidade_diaria)

- **StockDiario** (refeicao_id, data, stock)
  - controlo do stock disponível por refeição em cada dia.

- **Carregamento** (id, id_utilizador, valor, data, funcionario_id)
  - regista carregamentos feitos por funcionário para um estudante.

- **Compra** (id, id_utilizador, id_refeicao, quantidade, data)
  - regista compras de refeições por estudantes.

## Modelo Relacional (3FN)
- UTILIZADOR(id PK, tipo, nome, numero UNIQUE, curso_departamento, email, saldo, username UNIQUE, password_hash)
- REFEICAO(id PK, nome, categoria, preco, quantidade_diaria)
- STOCK_DIARIO(refeicao_id PK/FK, data PK, stock)
- CARREGAMENTO(id PK, id_utilizador FK, valor, data, funcionario_id FK)
- COMPRA(id PK, id_utilizador FK, id_refeicao FK, quantidade, data)

## Diagrama ER (Mermaid)

```mermaid
erDiagram
  UTILIZADOR ||--o{ CARREGAMENTO : recebe
  UTILIZADOR ||--o{ COMPRA : faz
  UTILIZADOR ||--o{ CARREGAMENTO : regista
  REFEICAO   ||--o{ COMPRA : inclui
  REFEICAO   ||--o{ STOCK_DIARIO : tem

  UTILIZADOR {
    int id PK
    string tipo
    string nome
    string numero
    string curso_departamento
    string email
    float saldo
    string username
    string password_hash
  }
  REFEICAO {
    int id PK
    string nome
    string categoria
    float preco
    int quantidade_diaria
  }
  STOCK_DIARIO {
    int refeicao_id PK
    string data PK
    int stock
  }
  CARREGAMENTO {
    int id PK
    int id_utilizador FK
    float valor
    string data
    int funcionario_id FK
  }
  COMPRA {
    int id PK
    int id_utilizador FK
    int id_refeicao FK
    int quantidade
    string data
  }
```
