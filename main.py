import tkinter as tk
from tkinter import ttk, messagebox

from database.db import (
    criar_tabela,
    inserir_movimentacao,
    listar_movimentacoes,
    atualizar_movimentacao,
    excluir_movimentacao
)
from graficos import abrir_janela_graficos

criar_tabela()

janela = tk.Tk()

janela.title("Personal Finance Manager")
janela.geometry("1000x780")
janela.configure(bg="#F4F6F8")


CATEGORIAS = [
    "Alimentação",
    "Transporte",
    "Salário",
    "Lazer",
    "Moradia",
    "Outros"
]

TIPOS = ["Receita", "Despesa"]

total_receitas = 0
total_despesas = 0


def formatar_valor(valor):
    return f"R$ {valor:.2f}".replace(".", ",")


def validar_campos(descricao, valor_digitado, parent=None):
    """Valida descrição e valor. Devolve o valor (float) ou None se inválido."""

    if not descricao.strip() or not valor_digitado.strip():
        messagebox.showwarning(
            "Atenção",
            "Preencha a descrição e o valor.",
            parent=parent
        )
        return None

    try:
        valor = float(valor_digitado.strip().replace(",", "."))

    except ValueError:
        messagebox.showerror(
            "Erro",
            "Digite um valor numérico válido.",
            parent=parent
        )
        return None

    if valor <= 0:
        messagebox.showwarning(
            "Atenção",
            "O valor deve ser maior que zero.",
            parent=parent
        )
        return None

    return valor


titulo = tk.Label(
    janela,
    text="Personal Finance Manager",
    font=("Arial", 22, "bold"),
    bg="#F4F6F8",
    fg="#222222"
)

titulo.pack(pady=20)


area_cartoes = tk.Frame(janela, bg="#F4F6F8")
area_cartoes.pack(pady=10)


def criar_cartao(nome, cor):

    cartao = tk.Frame(
        area_cartoes,
        bg="white",
        width=280,
        height=120
    )

    cartao.pack(side="left", padx=10)
    cartao.pack_propagate(False)

    tk.Label(
        cartao,
        text=nome,
        font=("Arial", 12),
        bg="white",
        fg="#777777"
    ).pack(pady=(20, 5))

    valor = tk.Label(
        cartao,
        text="R$ 0,00",
        font=("Arial", 22, "bold"),
        bg="white",
        fg=cor
    )

    valor.pack()

    return valor


valor_saldo = criar_cartao("SALDO TOTAL", "#222222")
valor_receitas = criar_cartao("RECEITAS", "#16A36A")
valor_despesas = criar_cartao("DESPESAS", "#DC4545")


titulo_formulario = tk.Label(
    janela,
    text="Nova movimentação",
    font=("Arial", 16, "bold"),
    bg="#F4F6F8",
    fg="#222222"
)

titulo_formulario.pack(anchor="w", padx=50, pady=(25, 10))


formulario = tk.Frame(janela, bg="#F4F6F8")
formulario.pack(padx=50, fill="x")


tk.Label(
    formulario,
    text="Descrição",
    bg="#F4F6F8"
).grid(row=0, column=0, sticky="w")

campo_descricao = tk.Entry(formulario, width=25)
campo_descricao.grid(row=1, column=0, padx=(0, 15), pady=5)


tk.Label(
    formulario,
    text="Valor (R$)",
    bg="#F4F6F8"
).grid(row=0, column=1, sticky="w")

campo_valor = tk.Entry(formulario, width=15)
campo_valor.grid(row=1, column=1, padx=(0, 15), pady=5)


tk.Label(
    formulario,
    text="Tipo",
    bg="#F4F6F8"
).grid(row=0, column=2, sticky="w")

tipo_selecionado = tk.StringVar(value="Despesa")

opcao_tipo = ttk.Combobox(
    formulario,
    textvariable=tipo_selecionado,
    values=TIPOS,
    state="readonly",
    width=12
)

opcao_tipo.grid(row=1, column=2, padx=(0, 15), pady=5)


tk.Label(
    formulario,
    text="Categoria",
    bg="#F4F6F8"
).grid(row=0, column=3, sticky="w")

categoria_selecionada = tk.StringVar(value="Outros")

opcao_categoria = ttk.Combobox(
    formulario,
    textvariable=categoria_selecionada,
    values=CATEGORIAS,
    state="readonly",
    width=15
)

opcao_categoria.grid(row=1, column=3, pady=5)


def atualizar_dashboard():

    saldo = total_receitas - total_despesas

    valor_saldo.config(text=formatar_valor(saldo))
    valor_receitas.config(text=formatar_valor(total_receitas))
    valor_despesas.config(text=formatar_valor(total_despesas))


def carregar_movimentacoes():
    """Lê o banco, refaz a tabela e recalcula os totais do dashboard."""

    global total_receitas, total_despesas

    total_receitas = 0
    total_despesas = 0

    tabela.delete(*tabela.get_children())

    for id_mov, descricao, valor, tipo, categoria in listar_movimentacoes():

        if tipo == "Receita":
            total_receitas += valor

        else:
            total_despesas += valor

        tabela.insert(
            "",
            "end",
            iid=str(id_mov),
            values=(
                descricao,
                formatar_valor(valor),
                tipo,
                categoria
            )
        )

    atualizar_dashboard()


def adicionar_movimentacao():

    descricao = campo_descricao.get().strip()
    tipo = tipo_selecionado.get()
    categoria = categoria_selecionada.get()

    valor = validar_campos(descricao, campo_valor.get())

    if valor is None:
        return

    try:
        inserir_movimentacao(descricao, valor, tipo, categoria)

    except Exception as erro:
        messagebox.showerror(
            "Erro no banco de dados",
            f"Não foi possível salvar a movimentação.\n\n{erro}"
        )
        return

    carregar_movimentacoes()

    campo_descricao.delete(0, tk.END)
    campo_valor.delete(0, tk.END)


def obter_selecionada():
    """Devolve o id da linha selecionada ou None (avisando o usuário)."""

    selecionados = tabela.selection()

    if not selecionados:
        messagebox.showinfo(
            "Selecione uma linha",
            "Clique em uma movimentação do histórico primeiro."
        )
        return None

    return int(selecionados[0])


def excluir_selecionada():

    id_mov = obter_selecionada()

    if id_mov is None:
        return

    descricao = tabela.item(str(id_mov), "values")[0]

    confirmou = messagebox.askyesno(
        "Excluir movimentação",
        f"Deseja excluir \"{descricao}\"?\n\nEssa ação não pode ser desfeita."
    )

    if not confirmou:
        return

    try:
        excluir_movimentacao(id_mov)

    except Exception as erro:
        messagebox.showerror(
            "Erro no banco de dados",
            f"Não foi possível excluir a movimentação.\n\n{erro}"
        )
        return

    carregar_movimentacoes()


def editar_selecionada(evento=None):

    id_mov = obter_selecionada()

    if id_mov is None:
        return

    descricao_atual, valor_atual, tipo_atual, categoria_atual = (
        tabela.item(str(id_mov), "values")
    )

    # "R$ 12,50" -> "12,50"
    valor_atual = valor_atual.replace("R$", "").strip()

    dialogo = tk.Toplevel(janela)
    dialogo.title("Editar movimentação")
    dialogo.geometry("360x340")
    dialogo.configure(bg="#F4F6F8")
    dialogo.resizable(False, False)
    dialogo.transient(janela)
    dialogo.grab_set()

    corpo = tk.Frame(dialogo, bg="#F4F6F8")
    corpo.pack(padx=30, pady=20, fill="x")

    tk.Label(corpo, text="Descrição", bg="#F4F6F8").pack(anchor="w")
    edicao_descricao = tk.Entry(corpo)
    edicao_descricao.insert(0, descricao_atual)
    edicao_descricao.pack(fill="x", pady=(0, 10))

    tk.Label(corpo, text="Valor (R$)", bg="#F4F6F8").pack(anchor="w")
    edicao_valor = tk.Entry(corpo)
    edicao_valor.insert(0, valor_atual)
    edicao_valor.pack(fill="x", pady=(0, 10))

    tk.Label(corpo, text="Tipo", bg="#F4F6F8").pack(anchor="w")
    edicao_tipo = ttk.Combobox(
        corpo,
        values=TIPOS,
        state="readonly"
    )
    edicao_tipo.set(tipo_atual)
    edicao_tipo.pack(fill="x", pady=(0, 10))

    tk.Label(corpo, text="Categoria", bg="#F4F6F8").pack(anchor="w")
    edicao_categoria = ttk.Combobox(
        corpo,
        values=CATEGORIAS,
        state="readonly"
    )
    edicao_categoria.set(categoria_atual)
    edicao_categoria.pack(fill="x", pady=(0, 10))

    def salvar_edicao():

        descricao = edicao_descricao.get().strip()

        valor = validar_campos(
            descricao,
            edicao_valor.get(),
            parent=dialogo
        )

        if valor is None:
            return

        try:
            atualizar_movimentacao(
                id_mov,
                descricao,
                valor,
                edicao_tipo.get(),
                edicao_categoria.get()
            )

        except Exception as erro:
            messagebox.showerror(
                "Erro no banco de dados",
                f"Não foi possível salvar as alterações.\n\n{erro}",
                parent=dialogo
            )
            return

        dialogo.destroy()
        carregar_movimentacoes()

    botoes_dialogo = tk.Frame(dialogo, bg="#F4F6F8")
    botoes_dialogo.pack(pady=5)

    tk.Button(
        botoes_dialogo,
        text="Salvar alterações",
        command=salvar_edicao,
        bg="#2563EB",
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        padx=15,
        pady=6
    ).pack(side="left", padx=5)

    tk.Button(
        botoes_dialogo,
        text="Cancelar",
        command=dialogo.destroy,
        bg="#E5E7EB",
        fg="#222222",
        font=("Arial", 10),
        relief="flat",
        padx=15,
        pady=6
    ).pack(side="left", padx=5)

    edicao_descricao.focus_set()


botao_adicionar = tk.Button(
    janela,
    text="Adicionar movimentação",
    command=adicionar_movimentacao,
    bg="#2563EB",
    fg="white",
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=15,
    pady=8
)

botao_adicionar.pack(pady=15)


titulo_historico = tk.Label(
    janela,
    text="Histórico de movimentações",
    font=("Arial", 16, "bold"),
    bg="#F4F6F8",
    fg="#222222"
)

titulo_historico.pack(anchor="w", padx=50, pady=(15, 10))


tabela = ttk.Treeview(
    janela,
    columns=("descricao", "valor", "tipo", "categoria"),
    show="headings",
    height=10,
    selectmode="browse"
)

tabela.heading("descricao", text="Descrição")
tabela.heading("valor", text="Valor")
tabela.heading("tipo", text="Tipo")
tabela.heading("categoria", text="Categoria")

tabela.column("descricao", width=300)
tabela.column("valor", width=150)
tabela.column("tipo", width=150)
tabela.column("categoria", width=200)

tabela.pack(padx=50, fill="x")

# Duplo clique em uma linha abre a edição
tabela.bind("<Double-1>", editar_selecionada)


area_botoes = tk.Frame(janela, bg="#F4F6F8")
area_botoes.pack(pady=15)

botao_editar = tk.Button(
    area_botoes,
    text="Editar selecionada",
    command=editar_selecionada,
    bg="#F59E0B",
    fg="white",
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=15,
    pady=8
)

botao_editar.pack(side="left", padx=8)

botao_excluir = tk.Button(
    area_botoes,
    text="Excluir selecionada",
    command=excluir_selecionada,
    bg="#DC4545",
    fg="white",
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=15,
    pady=8
)

botao_excluir.pack(side="left", padx=8)


def abrir_graficos():
    abrir_janela_graficos(janela, listar_movimentacoes())


botao_graficos = tk.Button(
    area_botoes,
    text="Ver gráficos",
    command=abrir_graficos,
    bg="#16A36A",
    fg="white",
    font=("Arial", 10, "bold"),
    relief="flat",
    padx=15,
    pady=8
)

botao_graficos.pack(side="left", padx=8)


carregar_movimentacoes()

janela.mainloop()