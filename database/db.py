import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "finance.db"


def conectar():
    return sqlite3.connect(DB_PATH)


def criar_tabela():
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            tipo TEXT NOT NULL,
            categoria TEXT NOT NULL,
            data TEXT
        )
    """)

    # Migração: bancos criados antes da coluna "data" ganham a coluna,
    # e os registros antigos recebem a data de hoje.
    cursor.execute("PRAGMA table_info(movimentacoes)")
    colunas = [linha[1] for linha in cursor.fetchall()]

    if "data" not in colunas:
        cursor.execute("ALTER TABLE movimentacoes ADD COLUMN data TEXT")

    cursor.execute("""
        UPDATE movimentacoes
        SET data = date('now', 'localtime')
        WHERE data IS NULL
    """)

    conexao.commit()
    conexao.close()


def inserir_movimentacao(descricao, valor, tipo, categoria, data):
    """Salva uma movimentação (data em AAAA-MM-DD) e devolve o id gerado."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        """
        INSERT INTO movimentacoes (descricao, valor, tipo, categoria, data)
        VALUES (?, ?, ?, ?, ?)
        """,
        (descricao, valor, tipo, categoria, data)
    )

    novo_id = cursor.lastrowid

    conexao.commit()
    conexao.close()

    return novo_id


def listar_movimentacoes(
    tipo=None,
    categoria=None,
    data_inicial=None,
    data_final=None
):
    """
    Devolve as movimentações como (id, descricao, valor, tipo, categoria, data).
    Todos os filtros são opcionais; datas no formato AAAA-MM-DD.
    """
    consulta = """
        SELECT id, descricao, valor, tipo, categoria, data
        FROM movimentacoes
    """

    condicoes = []
    parametros = []

    if tipo:
        condicoes.append("tipo = ?")
        parametros.append(tipo)

    if categoria:
        condicoes.append("categoria = ?")
        parametros.append(categoria)

    if data_inicial:
        condicoes.append("data >= ?")
        parametros.append(data_inicial)

    if data_final:
        condicoes.append("data <= ?")
        parametros.append(data_final)

    if condicoes:
        consulta += " WHERE " + " AND ".join(condicoes)

    consulta += " ORDER BY data, id"

    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(consulta, parametros)
    linhas = cursor.fetchall()

    conexao.close()

    return linhas


def atualizar_movimentacao(id_mov, descricao, valor, tipo, categoria, data):
    """Altera os dados de uma movimentação existente."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        """
        UPDATE movimentacoes
        SET descricao = ?, valor = ?, tipo = ?, categoria = ?, data = ?
        WHERE id = ?
        """,
        (descricao, valor, tipo, categoria, data, id_mov)
    )

    conexao.commit()
    conexao.close()


def excluir_movimentacao(id_mov):
    """Remove uma movimentação pelo id."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        "DELETE FROM movimentacoes WHERE id = ?",
        (id_mov,)
    )

    conexao.commit()
    conexao.close()
