-- SmartCanteen (SQLite) - schema + seed data
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS compra;
DROP TABLE IF EXISTS carregamento;
DROP TABLE IF EXISTS stock_diario;
DROP TABLE IF EXISTS refeicao;
DROP TABLE IF EXISTS utilizador;

CREATE TABLE utilizador (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo TEXT NOT NULL CHECK(tipo IN ('estudante','funcionario')),
    nome TEXT NOT NULL,
    numero TEXT NOT NULL UNIQUE,
    curso_departamento TEXT,
    email TEXT,
    saldo REAL NOT NULL DEFAULT 0,
    username TEXT UNIQUE,
    password_hash TEXT
);

CREATE TABLE refeicao (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    categoria TEXT NOT NULL,
    preco REAL NOT NULL CHECK(preco >= 0),
    quantidade_diaria INTEGER NOT NULL CHECK(quantidade_diaria >= 0)
);

-- stock diário por refeição e data (YYYY-MM-DD)
CREATE TABLE stock_diario (
    refeicao_id INTEGER NOT NULL,
    data TEXT NOT NULL,
    stock INTEGER NOT NULL CHECK(stock >= 0),
    PRIMARY KEY (refeicao_id, data),
    FOREIGN KEY (refeicao_id) REFERENCES refeicao(id) ON DELETE CASCADE
);

CREATE TABLE carregamento (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_utilizador INTEGER NOT NULL,
    valor REAL NOT NULL CHECK(valor > 0),
    data TEXT NOT NULL,
    funcionario_id INTEGER,
    FOREIGN KEY(id_utilizador) REFERENCES utilizador(id) ON DELETE CASCADE,
    FOREIGN KEY(funcionario_id) REFERENCES utilizador(id) ON DELETE SET NULL
);

CREATE TABLE compra (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_utilizador INTEGER NOT NULL,
    id_refeicao INTEGER NOT NULL,
    quantidade INTEGER NOT NULL DEFAULT 1 CHECK(quantidade > 0),
    data TEXT NOT NULL,
    FOREIGN KEY(id_utilizador) REFERENCES utilizador(id) ON DELETE CASCADE,
    FOREIGN KEY(id_refeicao) REFERENCES refeicao(id) ON DELETE CASCADE
);

-- Índices para relatórios
CREATE INDEX idx_compra_data ON compra(data);
CREATE INDEX idx_compra_utilizador ON compra(id_utilizador);
CREATE INDEX idx_compra_refeicao ON compra(id_refeicao);
CREATE INDEX idx_carregamento_data ON carregamento(data);

-- Dados de exemplo
INSERT INTO utilizador (tipo, nome, numero, curso_departamento, email, saldo, username, password_hash)
VALUES
('funcionario', 'Gestor Cantina', 'F0001', 'Serviços', 'gestor@um.edu.cv', 0, 'admin', 'admin');

INSERT INTO utilizador (tipo, nome, numero, curso_departamento, email, saldo)
VALUES
('estudante', 'Ana Monteiro', 'E2025001', 'EISC', 'ana@um.edu.cv', 1000),
('estudante', 'Carlos Silva', 'E2025002', 'EISC', 'carlos@um.edu.cv', 500);

INSERT INTO refeicao (nome, categoria, preco, quantidade_diaria)
VALUES
('Prato do Dia', 'Almoço', 250, 50),
('Sopa', 'Almoço', 100, 80),
('Sandes', 'Lanche', 150, 60),
('Sumo', 'Bebida', 80, 120);

-- Views de relatórios
DROP VIEW IF EXISTS v_refeicoes_mais_vendidas;
CREATE VIEW v_refeicoes_mais_vendidas AS
SELECT r.id, r.nome, r.categoria, SUM(c.quantidade) AS total_vendido
FROM compra c
JOIN refeicao r ON r.id = c.id_refeicao
GROUP BY r.id, r.nome, r.categoria
ORDER BY total_vendido DESC;

DROP VIEW IF EXISTS v_total_compras_por_estudante;
CREATE VIEW v_total_compras_por_estudante AS
SELECT u.id, u.nome, u.numero, COUNT(c.id) AS total_compras, COALESCE(SUM(c.quantidade),0) AS total_itens
FROM utilizador u
LEFT JOIN compra c ON c.id_utilizador = u.id
WHERE u.tipo = 'estudante'
GROUP BY u.id, u.nome, u.numero
ORDER BY total_itens DESC;

DROP VIEW IF EXISTS v_vendas_por_categoria;
CREATE VIEW v_vendas_por_categoria AS
SELECT r.categoria, COALESCE(SUM(c.quantidade),0) AS total_itens, COALESCE(SUM(c.quantidade * r.preco),0) AS total_valor
FROM compra c
JOIN refeicao r ON r.id = c.id_refeicao
GROUP BY r.categoria
ORDER BY total_valor DESC;

DROP VIEW IF EXISTS v_movimentos_diarios;
CREATE VIEW v_movimentos_diarios AS
SELECT d.data,
       COALESCE(d.total_carregamentos,0) AS total_carregamentos,
       COALESCE(d.total_compras,0) AS total_compras,
       COALESCE(d.valor_carregado,0) AS valor_carregado,
       COALESCE(d.valor_vendido,0) AS valor_vendido
FROM (
  SELECT x.data AS data,
         SUM(x.total_carregamentos) AS total_carregamentos,
         SUM(x.total_compras) AS total_compras,
         SUM(x.valor_carregado) AS valor_carregado,
         SUM(x.valor_vendido) AS valor_vendido
  FROM (
    SELECT data, COUNT(*) AS total_carregamentos, 0 AS total_compras,
           SUM(valor) AS valor_carregado, 0 AS valor_vendido
    FROM carregamento GROUP BY data
    UNION ALL
    SELECT c.data, 0, COUNT(*), 0,
           SUM(c.quantidade * r.preco)
    FROM compra c JOIN refeicao r ON r.id = c.id_refeicao
    GROUP BY c.data
  ) x
  GROUP BY x.data
) d;
