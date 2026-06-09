#!/usr/bin/env python3
"""
Gerenciador de Despesas - CLI
Permite registrar, listar, filtrar e gerar relatórios de despesas.
Os dados são salvos em despesas.json no mesmo diretório.
"""

import json
import os
import sys
from datetime import datetime

ARQUIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "despesas.json")
CATEGORIAS = ["alimentacao", "transporte", "moradia", "lazer", "saude", "outros"]


def carregar() -> list:
    if os.path.exists(ARQUIVO):
        with open(ARQUIVO, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def salvar(despesas: list) -> None:
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(despesas, f, ensure_ascii=False, indent=2)


def adicionar(despesas: list) -> None:
    descricao = input("Descrição: ").strip()
    if not descricao:
        print("❌ Descrição não pode ser vazia.")
        return

    try:
        valor = float(input("Valor (R$): ").replace(",", "."))
        if valor <= 0:
            raise ValueError
    except ValueError:
        print("❌ Valor inválido.")
        return

    print("Categorias:", ", ".join(CATEGORIAS))
    categoria = input("Categoria: ").strip().lower() or "outros"
    if categoria not in CATEGORIAS:
        categoria = "outros"

    data = input("Data (AAAA-MM-DD, Enter = hoje): ").strip()
    if not data:
        data = datetime.now().strftime("%Y-%m-%d")
    else:
        try:
            datetime.strptime(data, "%Y-%m-%d")
        except ValueError:
            print("❌ Data inválida.")
            return

    despesas.append({
        "id": max([d["id"] for d in despesas], default=0) + 1,
        "descricao": descricao,
        "valor": valor,
        "categoria": categoria,
        "data": data,
    })
    salvar(despesas)
    print(f"✅ Despesa '{descricao}' adicionada!")


def listar(despesas: list, filtro_categoria: str | None = None) -> None:
    itens = [d for d in despesas if not filtro_categoria or d["categoria"] == filtro_categoria]
    if not itens:
        print("Nenhuma despesa encontrada.")
        return

    print(f"\n{'ID':<4}{'Data':<12}{'Categoria':<14}{'Valor':>12}  Descrição")
    print("-" * 60)
    for d in sorted(itens, key=lambda x: x["data"]):
        print(f"{d['id']:<4}{d['data']:<12}{d['categoria']:<14}R$ {d['valor']:>9.2f}  {d['descricao']}")
    total = sum(d["valor"] for d in itens)
    print("-" * 60)
    print(f"{'TOTAL':>30}: R$ {total:.2f}\n")


def remover(despesas: list) -> None:
    try:
        id_ = int(input("ID da despesa a remover: "))
    except ValueError:
        print("❌ ID inválido.")
        return
    for d in despesas:
        if d["id"] == id_:
            despesas.remove(d)
            salvar(despesas)
            print(f"✅ Despesa '{d['descricao']}' removida.")
            return
    print("❌ Despesa não encontrada.")


def relatorio(despesas: list) -> None:
    if not despesas:
        print("Nenhuma despesa registrada.")
        return

    total = sum(d["valor"] for d in despesas)
    print("\n📊 RELATÓRIO POR CATEGORIA")
    print("-" * 44)
    por_categoria: dict[str, float] = {}
    for d in despesas:
        por_categoria[d["categoria"]] = por_categoria.get(d["categoria"], 0) + d["valor"]

    for cat, valor in sorted(por_categoria.items(), key=lambda x: -x[1]):
        pct = valor / total * 100
        barra = "█" * int(pct / 5)
        print(f"{cat:<14}R$ {valor:>9.2f}  {pct:5.1f}% {barra}")
    print("-" * 44)
    print(f"{'TOTAL':<14}R$ {total:>9.2f}\n")

    # Relatório mensal
    print("📅 GASTOS POR MÊS")
    por_mes: dict[str, float] = {}
    for d in despesas:
        mes = d["data"][:7]
        por_mes[mes] = por_mes.get(mes, 0) + d["valor"]
    for mes, valor in sorted(por_mes.items()):
        print(f"{mes}: R$ {valor:.2f}")
    print()


def menu() -> None:
    despesas = carregar()
    acoes = {
        "1": lambda: adicionar(despesas),
        "2": lambda: listar(despesas),
        "3": lambda: listar(despesas, input("Categoria: ").strip().lower()),
        "4": lambda: remover(despesas),
        "5": lambda: relatorio(despesas),
    }
    while True:
        print("=" * 40)
        print("💰 GERENCIADOR DE DESPESAS")
        print("=" * 40)
        print("1. Adicionar despesa")
        print("2. Listar todas")
        print("3. Listar por categoria")
        print("4. Remover despesa")
        print("5. Relatório")
        print("0. Sair")
        opcao = input("\nEscolha: ").strip()
        if opcao == "0":
            print("Até logo! 👋")
            break
        acao = acoes.get(opcao)
        if acao:
            acao()
        else:
            print("❌ Opção inválida.")


if __name__ == "__main__":
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print("\nAté logo! 👋")
        sys.exit(0)
