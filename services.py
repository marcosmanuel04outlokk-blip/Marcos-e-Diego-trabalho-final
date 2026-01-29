import hashlib
import secrets
from dataclasses import dataclass
from datetime import date
from typing import List, Optional, Tuple

from db import connect


def today_str() -> str:
    return date.today().isoformat()


def hash_password(password: str, salt: Optional[str] = None) -> str:
    """Return salt$sha256(salt+password)."""
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(stored: Optional[str], candidate: str) -> bool:
    if not stored:
        return False
    # legacy / seed support: allow plain 'admin'
    if "$" not in stored:
        return stored == candidate
    salt, digest = stored.split("$", 1)
    cand = hashlib.sha256((salt + candidate).encode("utf-8")).hexdigest()
    return secrets.compare_digest(digest, cand)


@dataclass
class User:
    id: int
    tipo: str
    nome: str
    numero: str
    curso_departamento: str
    email: str
    saldo: float
    username: Optional[str] = None


@dataclass
class Meal:
    id: int
    nome: str
    categoria: str
    preco: float
    quantidade_diaria: int
    stock_hoje: int


# ---------- Auth ----------

def login_funcionario(username: str, password: str) -> Optional[User]:
    conn = connect()
    try:
        row = conn.execute(
            "SELECT * FROM utilizador WHERE tipo='funcionario' AND username=?",
            (username.strip(),),
        ).fetchone()
        if not row:
            return None
        if not verify_password(row["password_hash"], password):
            return None

        # If it's legacy plain password, upgrade to salted hash
        if row["password_hash"] and "$" not in row["password_hash"]:
            conn.execute(
                "UPDATE utilizador SET password_hash=? WHERE id=?",
                (hash_password(password), row["id"]),
            )
            conn.commit()

        return User(
            id=row["id"],
            tipo=row["tipo"],
            nome=row["nome"],
            numero=row["numero"],
            curso_departamento=row["curso_departamento"] or "",
            email=row["email"] or "",
            saldo=float(row["saldo"] or 0),
            username=row["username"],
        )
    finally:
        conn.close()


# ---------- Users ----------

def listar_estudantes() -> List[User]:
    conn = connect()
    try:
        rows = conn.execute(
            "SELECT * FROM utilizador WHERE tipo='estudante' ORDER BY nome"
        ).fetchall()
        return [
            User(
                id=r["id"],
                tipo=r["tipo"],
                nome=r["nome"],
                numero=r["numero"],
                curso_departamento=r["curso_departamento"] or "",
                email=r["email"] or "",
                saldo=float(r["saldo"] or 0),
                username=r["username"],
            )
            for r in rows
        ]
    finally:
        conn.close()


def criar_estudante(nome: str, numero: str, curso: str, email: str, saldo: float = 0.0) -> None:
    conn = connect()
    try:
        conn.execute(
            """INSERT INTO utilizador(tipo, nome, numero, curso_departamento, email, saldo)
               VALUES('estudante',?,?,?,?,?)""",
            (nome.strip(), numero.strip(), curso.strip(), email.strip(), float(saldo)),
        )
        conn.commit()
    finally:
        conn.close()


def atualizar_estudante(user_id: int, nome: str, numero: str, curso: str, email: str) -> None:
    conn = connect()
    try:
        conn.execute(
            """UPDATE utilizador
               SET nome=?, numero=?, curso_departamento=?, email=?
               WHERE id=? AND tipo='estudante'""",
            (nome.strip(), numero.strip(), curso.strip(), email.strip(), int(user_id)),
        )
        conn.commit()
    finally:
        conn.close()


def remover_estudante(user_id: int) -> None:
    conn = connect()
    try:
        conn.execute(
            "DELETE FROM utilizador WHERE id=? AND tipo='estudante'",
            (int(user_id),),
        )
        conn.commit()
    finally:
        conn.close()


# ---------- Meals + Stock ----------

def _ensure_stock_for_today(conn) -> None:
    hoje = today_str()
    # create missing rows for today
    conn.execute(
        """INSERT INTO stock_diario(refeicao_id, data, stock)
           SELECT r.id, ?, r.quantidade_diaria
           FROM refeicao r
           WHERE NOT EXISTS(
               SELECT 1 FROM stock_diario s WHERE s.refeicao_id=r.id AND s.data=?
           )""",
        (hoje, hoje),
    )


def listar_refeicoes_hoje() -> List[Meal]:
    conn = connect()
    try:
        _ensure_stock_for_today(conn)
        conn.commit()
        hoje = today_str()
        rows = conn.execute(
            """SELECT r.*, s.stock AS stock_hoje
               FROM refeicao r
               JOIN stock_diario s ON s.refeicao_id=r.id AND s.data=?
               ORDER BY r.categoria, r.nome""",
            (hoje,),
        ).fetchall()
        return [
            Meal(
                id=r["id"],
                nome=r["nome"],
                categoria=r["categoria"],
                preco=float(r["preco"]),
                quantidade_diaria=int(r["quantidade_diaria"]),
                stock_hoje=int(r["stock_hoje"]),
            )
            for r in rows
        ]
    finally:
        conn.close()


def criar_refeicao(nome: str, categoria: str, preco: float, quantidade_diaria: int) -> None:
    conn = connect()
    try:
        conn.execute(
            """INSERT INTO refeicao(nome, categoria, preco, quantidade_diaria)
               VALUES(?,?,?,?)""",
            (nome.strip(), categoria.strip(), float(preco), int(quantidade_diaria)),
        )
        _ensure_stock_for_today(conn)
        conn.commit()
    finally:
        conn.close()


def atualizar_refeicao(refeicao_id: int, nome: str, categoria: str, preco: float, quantidade_diaria: int) -> None:
    conn = connect()
    try:
        conn.execute(
            """UPDATE refeicao
               SET nome=?, categoria=?, preco=?, quantidade_diaria=?
               WHERE id=?""",
            (nome.strip(), categoria.strip(), float(preco), int(quantidade_diaria), int(refeicao_id)),
        )
        # Do not retroactively change old days; ensure today exists with possibly new daily qty if missing
        _ensure_stock_for_today(conn)
        conn.commit()
    finally:
        conn.close()


def remover_refeicao(refeicao_id: int) -> None:
    conn = connect()
    try:
        conn.execute("DELETE FROM refeicao WHERE id=?", (int(refeicao_id),))
        conn.commit()
    finally:
        conn.close()


def repor_stock_hoje(refeicao_id: int) -> None:
    """Reset stock for today to quantidade_diaria (useful for testing)."""
    conn = connect()
    try:
        hoje = today_str()
        qty = conn.execute("SELECT quantidade_diaria FROM refeicao WHERE id=?", (int(refeicao_id),)).fetchone()
        if not qty:
            return
        conn.execute(
            "INSERT OR REPLACE INTO stock_diario(refeicao_id,data,stock) VALUES(?,?,?)",
            (int(refeicao_id), hoje, int(qty[0])),
        )
        conn.commit()
    finally:
        conn.close()


# ---------- Top-ups and Purchases ----------

def carregar_saldo(estudante_id: int, valor: float, funcionario_id: int) -> Tuple[bool, str]:
    if valor <= 0:
        return False, "Valor inválido"

    conn = connect()
    try:
        row = conn.execute(
            "SELECT id, saldo FROM utilizador WHERE id=? AND tipo='estudante'",
            (int(estudante_id),),
        ).fetchone()
        if not row:
            return False, "Estudante não encontrado"

        hoje = today_str()
        conn.execute(
            "UPDATE utilizador SET saldo = saldo + ? WHERE id=?",
            (float(valor), int(estudante_id)),
        )
        conn.execute(
            "INSERT INTO carregamento(id_utilizador, valor, data, funcionario_id) VALUES(?,?,?,?)",
            (int(estudante_id), float(valor), hoje, int(funcionario_id)),
        )
        conn.commit()
        return True, "Carregamento efetuado"
    finally:
        conn.close()


def comprar_refeicao(estudante_id: int, refeicao_id: int, quantidade: int = 1) -> Tuple[bool, str]:
    if quantidade <= 0:
        return False, "Quantidade inválida"

    conn = connect()
    try:
        # Ensure today's stock rows exist.
        # _ensure_stock_for_today() performs INSERTs which start an implicit
        # transaction in sqlite3. We commit here so later write operations can
        # run cleanly without triggering "cannot start a transaction within a transaction".
        _ensure_stock_for_today(conn)
        conn.commit()

        hoje = today_str()

        est = conn.execute(
            "SELECT saldo FROM utilizador WHERE id=? AND tipo='estudante'",
            (int(estudante_id),),
        ).fetchone()
        if not est:
            return False, "Estudante não encontrado"

        meal = conn.execute(
            "SELECT preco FROM refeicao WHERE id=?",
            (int(refeicao_id),),
        ).fetchone()
        if not meal:
            return False, "Refeição não encontrada"

        stock = conn.execute(
            "SELECT stock FROM stock_diario WHERE refeicao_id=? AND data=?",
            (int(refeicao_id), hoje),
        ).fetchone()
        if not stock:
            return False, "Stock não disponível"

        preco = float(meal[0])
        saldo = float(est[0])
        total = preco * int(quantidade)

        if saldo < total:
            return False, "Saldo insuficiente"
        if int(stock[0]) < int(quantidade):
            return False, "Stock diário insuficiente"

        # Atomic write: saldo, stock, compra
        conn.execute(
            "UPDATE utilizador SET saldo = saldo - ? WHERE id=?",
            (total, int(estudante_id)),
        )
        conn.execute(
            "UPDATE stock_diario SET stock = stock - ? WHERE refeicao_id=? AND data=?",
            (int(quantidade), int(refeicao_id), hoje),
        )
        conn.execute(
            "INSERT INTO compra(id_utilizador, id_refeicao, quantidade, data) VALUES(?,?,?,?)",
            (int(estudante_id), int(refeicao_id), int(quantidade), hoje),
        )
        conn.commit()
        return True, "Compra registada"
    except Exception as e:
        conn.rollback()
        return False, f"Erro: {e}"
    finally:
        conn.close()


# ---------- Reports ----------

def relatorio_refeicoes_mais_vendidas():
    conn = connect()
    try:
        rows = conn.execute("SELECT * FROM v_refeicoes_mais_vendidas").fetchall()
        return rows
    finally:
        conn.close()


def relatorio_compras_por_estudante():
    conn = connect()
    try:
        rows = conn.execute("SELECT * FROM v_total_compras_por_estudante").fetchall()
        return rows
    finally:
        conn.close()


def relatorio_movimentos_diarios():
    conn = connect()
    try:
        rows = conn.execute("SELECT * FROM v_movimentos_diarios ORDER BY data DESC").fetchall()
        return rows
    finally:
        conn.close()


def relatorio_vendas_por_categoria():
    conn = connect()
    try:
        rows = conn.execute("SELECT * FROM v_vendas_por_categoria").fetchall()
        return rows
    finally:
        conn.close()
