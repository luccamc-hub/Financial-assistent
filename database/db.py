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
            categoria TEXT NOT NULL
        )
    """)

    conexao.commit()
    conexao.close()


def inserir_movimentacao(descricao, valor, tipo, categoria):
    """Salva uma movimentação e devolve o id gerado."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        """
        INSERT INTO movimentacoes (descricao, valor, tipo, categoria)
        VALUES (?, ?, ?, ?)
        """,
        (descricao, valor, tipo, categoria)
    )

    novo_id = cursor.lastrowid

    conexao.commit()
    conexao.close()

    return novo_id


def listar_movimentacoes():
    """Devolve todas as movimentações como (id, descricao, valor, tipo, categoria)."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute("""
        SELECT id, descricao, valor, tipo, categoria
        FROM movimentacoes
        ORDER BY id
    """)

    linhas = cursor.fetchall()

    conexao.close()

    return linhas


def atualizar_movimentacao(id_mov, descricao, valor, tipo, categoria):
    """Altera os dados de uma movimentação existente."""
    conexao = conectar()
    cursor = conexao.cursor()

    cursor.execute(
        """
        UPDATE movimentacoes
        SET descricao = ?, valor = ?, tipo = ?, categoria = ?
        WHERE id = ?
        """,
        (descricao, valor, tipo, categoria, id_mov)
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