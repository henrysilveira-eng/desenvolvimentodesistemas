import json
import re
from datetime import datetime
from pathlib import Path


ARQUIVO = Path(__file__).with_name("estoque.json")


# CADASTRO DOS PRODUTOS

def inteiro(valor, campo, minimo=0):
    texto = str(valor).strip()
    if not texto.isdecimal() or int(texto) < minimo:
        raise ValueError(f"{campo}: digite um número inteiro a partir de {minimo}.")
    return int(texto)


def ler_preco(valor):
    texto = str(valor).strip().replace(",", ".")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", texto):
        raise ValueError("Preço inválido. Use até duas casas decimais, como 79,90.")
    reais, _, centavos = texto.partition(".")
    total = int(reais) * 100 + int(centavos.ljust(2, "0"))
    if total == 0:
        raise ValueError("O preço precisa ser maior que zero.")
    return total


def moeda(centavos):
    return f"{centavos // 100},{centavos % 100:02d}"


def montar_produto(codigo, nome, quantidade, minimo, preco):
    nome = nome.strip()
    if not nome:
        raise ValueError("Informe o nome do produto.")
    return {
        "codigo": inteiro(codigo, "Código"),
        "nome": nome,
        "quantidade": inteiro(quantidade, "Quantidade"),
        "estoque_minimo": inteiro(minimo, "Estoque mínimo"),
        "preco_centavos": ler_preco(preco),
    }


def incluir_produto(dados, produto):
    if any(p["codigo"] == produto["codigo"] for p in dados["produtos"]):
        raise ValueError("Já existe um produto com esse código.")
    dados["produtos"].append(produto)


def buscar_produto(dados, codigo):
    for produto in dados["produtos"]:
        if produto["codigo"] == codigo:
            return produto
    raise ValueError("Produto não encontrado.")


def data_valida(texto):
    try:
        return datetime.strptime(texto, "%d/%m/%Y").strftime("%d/%m/%Y")
    except (TypeError, ValueError) as erro:
        raise ValueError("Informe uma data válida no formato DD/MM/AAAA.") from erro


def movimentar(dados, codigo, tipo, quantidade, data):
    produto = buscar_produto(dados, codigo)
    unidades = inteiro(quantidade, "Quantidade da movimentação", 1)
    data = data_valida(data)
    if tipo not in ("Entrada", "Saída"):
        raise ValueError("Escolha entrada ou saída.")
    if tipo == "Saída" and unidades > produto["quantidade"]:
        raise ValueError(f"Saída maior que o saldo disponível ({produto['quantidade']}).")

    saldo = produto["quantidade"] + (unidades if tipo == "Entrada" else -unidades)
    produto["quantidade"] = saldo
    # Guardar o nome da época preserva o histórico mesmo após excluir ou renomear o produto.
    dados["movimentacoes"].append({
        "codigo": codigo, "nome": produto["nome"], "tipo": tipo,
        "quantidade": unidades, "data": data, "saldo": saldo,
    })


# LEITURA E GRAVAÇÃO DO ESTOQUE

def validar_dados(dados):
    if not isinstance(dados, dict) or not isinstance(dados.get("produtos"), list):
        raise ValueError("Lista de produtos inválida.")
    if not isinstance(dados.get("movimentacoes"), list):
        raise ValueError("Histórico inválido.")
    codigos = set()
    for p in dados["produtos"]:
        campos = ("codigo", "quantidade", "estoque_minimo", "preco_centavos")
        if not isinstance(p, dict) or any(type(p.get(c)) is not int or p[c] < 0 for c in campos):
            raise ValueError("Produto com campo numérico inválido.")
        if p["preco_centavos"] == 0 or not isinstance(p.get("nome"), str) or not p["nome"].strip():
            raise ValueError("Nome ou preço inválido.")
        if p["codigo"] in codigos:
            raise ValueError("Código de produto repetido.")
        codigos.add(p["codigo"])
    for m in dados["movimentacoes"]:
        campos = ("codigo", "quantidade", "saldo")
        if not isinstance(m, dict) or any(type(m.get(c)) is not int or m[c] < 0 for c in campos):
            raise ValueError("Movimentação com campo numérico inválido.")
        if m["quantidade"] == 0 or m.get("tipo") not in ("Entrada", "Saída"):
            raise ValueError("Movimentação inválida.")
        if not isinstance(m.get("nome"), str) or not m["nome"].strip():
            raise ValueError("Movimentação sem nome de produto.")
        data_valida(m.get("data"))


def carregar():
    try:
        with ARQUIVO.open(encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        validar_dados(dados)
        return dados
    except FileNotFoundError:
        return {"produtos": [], "movimentacoes": []}
    except (ValueError, RecursionError) as erro:
        raise ValueError(f"Confira o arquivo {ARQUIVO.name}. {erro}") from erro


def salvar(anterior, novo):
    # O saldo e o histórico ficam juntos. A troca só ocorre após gravar o JSON inteiro.
    temporario = ARQUIVO.with_suffix(".json.tmp")
    try:
        arquivo = temporario.open("x", encoding="utf-8")
    except FileExistsError as erro:
        raise ValueError("Há uma gravação pendente. Tente novamente ou confira o README.") from erro
    try:
        with arquivo:
            if carregar() != anterior:
                raise ValueError("O estoque mudou em outra janela. Atualize a lista e tente novamente.")
            json.dump(novo, arquivo, ensure_ascii=False, indent=2)
            arquivo.write("\n")
        temporario.replace(ARQUIVO)
    except BaseException:
        temporario.unlink(missing_ok=True)
        raise
