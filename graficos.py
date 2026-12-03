import tkinter as tk
from tkinter import messagebox

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


COR_RECEITA = "#16A36A"
COR_DESPESA = "#DC4545"

CORES_PIZZA = [
    "#2563EB",
    "#F59E0B",
    "#8B5CF6",
    "#EC4899",
    "#14B8A6",
    "#6B7280"
]


def formatar_real(valor):
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def calcular_dados(movimentacoes):
    """Recebe linhas (id, descricao, valor, tipo, categoria, data) e devolve os totais."""

    total_receitas = 0
    total_despesas = 0
    despesas_por_categoria = {}

    for _, _, valor, tipo, categoria, _ in movimentacoes:

        if tipo == "Receita":
            total_receitas += valor

        else:
            total_despesas += valor
            despesas_por_categoria[categoria] = (
                despesas_por_categoria.get(categoria, 0) + valor
            )

    return total_receitas, total_despesas, despesas_por_categoria


def desenhar_barras(eixo, total_receitas, total_despesas):

    barras = eixo.bar(
        ["Receitas", "Despesas"],
        [total_receitas, total_despesas],
        color=[COR_RECEITA, COR_DESPESA],
        width=0.5
    )

    maior = max(total_receitas, total_despesas, 1)

    for barra, valor in zip(barras, [total_receitas, total_despesas]):
        eixo.text(
            barra.get_x() + barra.get_width() / 2,
            valor + maior * 0.02,
            formatar_real(valor),
            ha="center",
            fontsize=9,
            fontweight="bold"
        )

    eixo.set_ylim(0, maior * 1.15)
    eixo.set_title("Receitas x Despesas", fontsize=12, fontweight="bold")
    eixo.spines["top"].set_visible(False)
    eixo.spines["right"].set_visible(False)


def desenhar_pizza(eixo, despesas_por_categoria):

    eixo.set_title("Despesas por categoria", fontsize=12, fontweight="bold")

    if not despesas_por_categoria:
        eixo.text(
            0.5, 0.5,
            "Nenhuma despesa\ncadastrada",
            ha="center",
            va="center",
            transform=eixo.transAxes,
            color="#777777"
        )
        eixo.axis("off")
        return

    categorias = list(despesas_por_categoria.keys())
    valores = list(despesas_por_categoria.values())
    cores = [CORES_PIZZA[i % len(CORES_PIZZA)] for i in range(len(categorias))]

    eixo.pie(
        valores,
        labels=categorias,
        colors=cores,
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"edgecolor": "white"}
    )


def abrir_janela_graficos(janela, movimentacoes):
    """Abre uma janela com os gráficos a partir das movimentações do banco."""

    if not movimentacoes:
        messagebox.showinfo(
            "Sem dados",
            "Não há movimentações para exibir. "
            "Cadastre uma movimentação ou revise os filtros aplicados."
        )
        return

    total_receitas, total_despesas, despesas_por_categoria = (
        calcular_dados(movimentacoes)
    )

    dialogo = tk.Toplevel(janela)
    dialogo.title("Gráficos")
    dialogo.geometry("920x460")
    dialogo.configure(bg="#F4F6F8")

    figura = Figure(figsize=(9, 4.4), dpi=100, facecolor="#F4F6F8")

    eixo_barras = figura.add_subplot(1, 2, 1)
    eixo_pizza = figura.add_subplot(1, 2, 2)

    desenhar_barras(eixo_barras, total_receitas, total_despesas)
    desenhar_pizza(eixo_pizza, despesas_por_categoria)

    figura.tight_layout(pad=3)

    canvas = FigureCanvasTkAgg(figura, master=dialogo)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
