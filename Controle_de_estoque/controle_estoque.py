import tkinter as tk
from copy import deepcopy
from datetime import date
from tkinter import messagebox, ttk

import estoque


COR_FUNDO = "#101B2D"
COR_CARTAO = "#192840"
COR_TEXTO = "#EAF0F8"
COR_SECUNDARIA = "#B5C5DA"
COR_DESTAQUE = "#34D399"
COR_ALERTA = "#FFD295"


# ELEMENTOS DA INTERFACE

def botao(pai, texto, comando, principal=False):
    return tk.Button(
        pai, text=texto, command=comando, font=("Arial", 10, "bold"),
        bg=COR_DESTAQUE if principal else "#293E5C",
        fg=COR_FUNDO if principal else COR_TEXTO, activebackground="#A7F3D0",
        activeforeground=COR_FUNDO, relief="flat", padx=12, pady=7, cursor="hand2",
    )


def configurar_estilo(root):
    estilo = ttk.Style(root)
    estilo.theme_use("clam")
    estilo.configure("Treeview", background=COR_CARTAO, fieldbackground=COR_CARTAO,
                     foreground=COR_TEXTO, rowheight=32, font=("Arial", 10))
    estilo.configure("Treeview.Heading", background="#263A55", foreground=COR_TEXTO,
                     relief="flat", padding=6, font=("Arial", 10, "bold"))
    estilo.map("Treeview", background=[("selected", "#365879")],
               foreground=[("selected", "white")])


def criar_tabela(pai, colunas):
    quadro = tk.Frame(pai, bg=COR_CARTAO)
    quadro.pack(fill="both", expand=True)
    tabela = ttk.Treeview(quadro, columns=[c[0] for c in colunas],
                          show="headings", selectmode="browse")
    barra = ttk.Scrollbar(quadro, orient="vertical", command=tabela.yview)
    tabela.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    tabela.pack(side="left", fill="both", expand=True)
    for nome, largura in colunas:
        alinhamento = "w" if nome == "Produto" else "center"
        tabela.heading(nome, text=nome, anchor=alinhamento)
        tabela.column(nome, width=largura, minwidth=55, anchor=alinhamento)
    return tabela


def janela_dialogo(root, titulo):
    janela = tk.Toplevel(root)
    janela.title(titulo)
    janela.transient(root)
    janela.configure(bg=COR_CARTAO, padx=20, pady=16)
    janela.grab_set()
    janela.bind("<Escape>", lambda evento: janela.destroy())
    return janela


def campo(janela, linha, titulo, valor=""):
    tk.Label(janela, text=titulo, bg=COR_CARTAO, fg=COR_TEXTO,
             font=("Arial", 10)).grid(row=linha, column=0, sticky="w", padx=(0, 16), pady=6)
    entrada = ttk.Entry(janela, width=27)
    entrada.insert(0, valor)
    entrada.grid(row=linha, column=1, sticky="ew", pady=6)
    return entrada


# JANELA PRINCIPAL

def iniciar_app():
    root = tk.Tk()
    root.title("SENAI - Controle de Estoque")
    root.geometry("840x550")
    root.minsize(740, 460)
    root.configure(bg=COR_FUNDO)
    configurar_estilo(root)

    try:
        dados = estoque.carregar()
    except (OSError, ValueError) as erro:
        messagebox.showerror("Erro ao abrir o estoque", str(erro), parent=root)
        root.destroy()
        return

    painel = tk.Frame(root, bg=COR_FUNDO, padx=20, pady=18)
    painel.pack(fill="both", expand=True)
    tk.Label(painel, text="Controle de estoque", font=("Arial", 22, "bold"),
             bg=COR_FUNDO, fg=COR_TEXTO).pack(anchor="w", pady=(0, 14))

    def mostrar_produtos():
        tabela.delete(*tabela.get_children())
        produtos = sorted(dados["produtos"], key=lambda p: p["codigo"])
        termo = busca.get().strip().casefold()
        for p in produtos:
            baixo = p["quantidade"] <= p["estoque_minimo"]
            if apenas_baixo.get() and not baixo:
                continue
            if criterio.get() == "Nome" and termo not in p["nome"].casefold():
                continue
            if criterio.get() == "Código" and termo and termo.lstrip("0") != str(p["codigo"]).lstrip("0"):
                continue
            tabela.insert("", "end", iid=str(p["codigo"]), values=(
                p["codigo"], p["nome"], p["quantidade"], p["estoque_minimo"],
                "R$ " + estoque.moeda(p["preco_centavos"]),
            ), tags=("baixo",) if baixo else ())
        resumo.config(text=f"Produtos exibidos: {len(tabela.get_children())} de {len(produtos)}")

    def atualizar():
        nonlocal dados
        try:
            dados = estoque.carregar()
        except (OSError, ValueError) as erro:
            messagebox.showerror("Erro de leitura", str(erro), parent=root)
            return
        mostrar_produtos()

    def gravar(novo, pai):
        nonlocal dados
        try:
            estoque.salvar(dados, novo)
        except (OSError, ValueError) as erro:
            messagebox.showerror("Erro ao gravar", str(erro), parent=pai)
            return False
        dados = novo
        mostrar_produtos()
        return True

    def selecionado():
        selecao = tabela.selection()
        if not selecao:
            messagebox.showinfo("Escolha um produto", "Selecione uma linha da tabela.", parent=root)
            return None
        return estoque.buscar_produto(dados, int(selecao[0]))

    def formulario(editar=False):
        produto = selecionado() if editar else {}
        if produto is None:
            return
        janela = janela_dialogo(root, "Alterar produto" if editar else "Novo produto")
        codigo = campo(janela, 0, "Código", produto.get("codigo", ""))
        nome = campo(janela, 1, "Nome", produto.get("nome", ""))
        quantidade = campo(janela, 2, "Quantidade", produto.get("quantidade", 0))
        minimo = campo(janela, 3, "Estoque mínimo", produto.get("estoque_minimo", 0))
        preco = campo(janela, 4, "Preço unitário (R$)",
                      estoque.moeda(produto["preco_centavos"]) if editar else "")
        if editar:
            codigo.configure(state="readonly")
            quantidade.configure(state="readonly")
            nome.focus_set()
        else:
            codigo.focus_set()

        def confirmar():
            novo = deepcopy(dados)
            try:
                item = estoque.montar_produto(codigo.get(), nome.get(), quantidade.get(),
                                              minimo.get(), preco.get())
                if editar:
                    estoque.buscar_produto(novo, item["codigo"]).update(item)
                else:
                    estoque.incluir_produto(novo, item)
            except ValueError as erro:
                messagebox.showerror("Confira o cadastro", str(erro), parent=janela)
                return
            if gravar(novo, janela):
                janela.destroy()

        botao(janela, "Salvar produto", confirmar, True).grid(row=5, column=1, sticky="e", pady=(12, 0))
        janela.bind("<Return>", lambda evento: confirmar())

    def excluir():
        produto = selecionado()
        if produto and messagebox.askyesno("Excluir produto",
                f"Excluir {produto['nome']} (cód. {produto['codigo']})?", parent=root):
            novo = deepcopy(dados)
            novo["produtos"].remove(produto)
            gravar(novo, root)

    def movimentacao(tipo):
        produto = selecionado()
        if produto is None:
            return
        janela = janela_dialogo(root, tipo + " de mercadoria")
        tk.Label(janela, text=f"{produto['codigo']} · {produto['nome']}", bg=COR_CARTAO,
                 fg=COR_TEXTO, font=("Arial", 13, "bold"), wraplength=360).grid(
                     row=0, column=0, columnspan=2, sticky="w")
        tk.Label(janela, text=f"Saldo disponível: {produto['quantidade']}", bg=COR_CARTAO,
                 fg=COR_SECUNDARIA).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 10))
        quantidade = campo(janela, 2, "Quantidade")
        data = campo(janela, 3, "Data (DD/MM/AAAA)", date.today().strftime("%d/%m/%Y"))

        def confirmar():
            novo = deepcopy(dados)
            try:
                estoque.movimentar(novo, produto["codigo"], tipo, quantidade.get(), data.get())
            except ValueError as erro:
                messagebox.showerror("Confira a movimentação", str(erro), parent=janela)
                return
            if gravar(novo, janela):
                janela.destroy()

        botao(janela, "Registrar " + tipo.lower(), confirmar, True).grid(
            row=4, column=1, sticky="e", pady=(12, 0))
        quantidade.focus_set()
        janela.bind("<Return>", lambda evento: confirmar())

    def historico():
        janela = janela_dialogo(root, "Histórico de movimentações")
        janela.geometry("730x380")
        lista = criar_tabela(janela, [("Data", 100), ("Código", 65), ("Produto", 205),
                                     ("Tipo", 85), ("Quantidade", 95), ("Saldo após", 95)])
        for mov in reversed(dados["movimentacoes"]):
            lista.insert("", "end", values=tuple(mov[c] for c in
                         ("data", "codigo", "nome", "tipo", "quantidade", "saldo")))
        if not dados["movimentacoes"]:
            tk.Label(janela, text="Nenhuma entrada ou saída registrada.", bg=COR_CARTAO,
                     fg=COR_SECUNDARIA).pack(anchor="w", pady=(8, 0))

    def relatorio():
        janela = janela_dialogo(root, "Relatório do estoque")
        janela.geometry("740x410")
        produtos = dados["produtos"]
        total_unidades = sum(p["quantidade"] for p in produtos)
        valor_total = sum(p["quantidade"] * p["preco_centavos"] for p in produtos)
        baixos = [p for p in produtos if p["quantidade"] <= p["estoque_minimo"]]
        tk.Label(janela, text="Resumo do estoque", bg=COR_CARTAO, fg=COR_TEXTO,
                 font=("Arial", 16, "bold")).pack(anchor="w")
        tk.Label(janela, text=(f"{len(produtos)} produtos   ·   {total_unidades} unidades"
                              f"   ·   Valor em estoque: R$ {estoque.moeda(valor_total)}"),
                 bg=COR_CARTAO, fg=COR_TEXTO, font=("Arial", 11)).pack(anchor="w", pady=(6, 18))
        tk.Label(janela, text=f"Produtos no mínimo ou abaixo: {len(baixos)}", bg=COR_CARTAO,
                 fg=COR_ALERTA, font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 8))
        lista = criar_tabela(janela, [("Código", 75), ("Produto", 210), ("Quantidade", 100),
                                     ("Mínimo", 80), ("Situação", 110)])
        for p in sorted(baixos, key=lambda item: (item["quantidade"], item["codigo"])):
            lista.insert("", "end", values=(p["codigo"], p["nome"], p["quantidade"],
                         p["estoque_minimo"], "Em falta" if p["quantidade"] == 0 else "Baixo"))

    acoes = tk.Frame(painel, bg=COR_FUNDO)
    acoes.pack(fill="x", pady=(0, 12))
    botao(acoes, "Novo produto", formulario, True).pack(side="left", padx=(0, 6))
    botao(acoes, "Alterar", lambda: formulario(True)).pack(side="left", padx=(0, 6))
    botao(acoes, "Excluir", excluir).pack(side="left")

    botao(acoes, "Entrada", lambda: movimentacao("Entrada")).pack(side="left", padx=(18, 6))
    botao(acoes, "Saída", lambda: movimentacao("Saída")).pack(side="left")
    botao(acoes, "Histórico", historico).pack(side="right")

    filtros = tk.Frame(painel, bg=COR_FUNDO)
    filtros.pack(fill="x", pady=(0, 10))
    tk.Label(filtros, text="Buscar por", bg=COR_FUNDO, fg=COR_TEXTO).pack(side="left")
    criterio = ttk.Combobox(filtros, values=("Nome", "Código"), state="readonly", width=8)
    criterio.current(0)
    criterio.pack(side="left", padx=6)
    busca = tk.StringVar()
    ttk.Entry(filtros, textvariable=busca, width=22).pack(side="left", fill="x", expand=True)
    apenas_baixo = tk.BooleanVar()
    tk.Checkbutton(filtros, text="Somente estoque baixo", variable=apenas_baixo,
                   bg=COR_FUNDO, fg=COR_TEXTO, selectcolor=COR_CARTAO,
                   activebackground=COR_FUNDO, activeforeground=COR_DESTAQUE,
                   command=mostrar_produtos).pack(side="left", padx=(12, 0))
    busca.trace_add("write", lambda *_: mostrar_produtos())
    criterio.bind("<<ComboboxSelected>>", lambda evento: mostrar_produtos())

    colunas = [("Código", 80), ("Produto", 250), ("Quantidade", 100),
               ("Mínimo", 90), ("Preço unitário", 110)]
    tabela = criar_tabela(painel, colunas)
    tabela.tag_configure("baixo", foreground=COR_ALERTA)
    tabela.bind("<Double-1>", lambda evento: formulario(True) if tabela.identify_row(evento.y) else None)
    rodape = tk.Frame(painel, bg=COR_FUNDO)
    rodape.pack(fill="x", pady=(10, 0))
    resumo = tk.Label(rodape, bg=COR_FUNDO, fg=COR_SECUNDARIA, font=("Arial", 10))
    resumo.pack(side="left")
    botao(rodape, "Relatório", relatorio).pack(side="right", padx=(6, 0))
    botao(rodape, "Atualizar", atualizar).pack(side="right")
    mostrar_produtos()
    root.mainloop()


if __name__ == "__main__":
    iniciar_app()
