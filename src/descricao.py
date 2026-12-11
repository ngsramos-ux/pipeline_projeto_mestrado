"""
Análise descritiva da base consolidada (etapa 1): 69 universidades, 2016 a 2025.

Uso, a partir da pasta raiz do repositório:
    python -m src.descricao

Lê a base consolidada inteira e grava só resumos, que cabem no Excel, em
01_conferencia_e_consolidacao/analise_descritiva:
    descricao_base.xlsx   tabelas por universidade e ano, estatísticas, composição e pontos fora do comum
    graficos/             porte das universidades e evolução da VPD

Valores em R$ milhões, nominais (sem correção pela inflação).
"""
from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from src.indicadores import carregar_base
from src.qualidade import UNIVERSIDADES_FUNDACOES, UNIVERSIDADES_NOVAS

PASTA_BASE = Path("01_conferencia_e_consolidacao/base_consolidada")
PASTA_SAIDA = Path("01_conferencia_e_consolidacao/analise_descritiva")
UFNT = 26457
ANO_PRIMEIRO_EXERCICIO_NOVAS = 2020
MILHAO = 1e6
LIMITE_FORA_DO_COMUM = 2.0  # valor acima do dobro ou abaixo da metade da mediana dos outros anos

GRUPOS_VPD = {
    "31": "Pessoal e encargos",
    "32": "Benefícios previdenciários e assistenciais",
    "33": "Uso de bens, serviços e consumo de capital fixo",
    "34": "VPD financeiras",
    "35": "Transferências e delegações concedidas",
    "36": "Desvalorização e perda de ativos e incorporação de passivos",
    "37": "Tributárias",
    "38": "Custo das mercadorias e produtos vendidos e dos serviços prestados",
    "39": "Outras VPD",
}
GRUPOS_VPA = {
    "41": "Impostos, taxas e contribuições de melhoria",
    "42": "Contribuições",
    "43": "Exploração e venda de bens, serviços e direitos",
    "44": "VPA financeiras",
    "45": "Transferências e delegações recebidas",
    "46": "Valorização e ganhos com ativos e desincorporação de passivos",
    "49": "Outras VPA",
}
MEDIDAS_VALOR = ["vpd", "vpa", "resultado", "ativo", "ativo_circulante", "ativo_nao_circulante",
                 "passivo_circulante", "passivo_nao_circulante", "patrimonio_liquido"]
MEDIDAS_CONTAGEM = ["n_ugs", "n_contas", "n_linhas"]
COR_AUTARQUIA, COR_FUNDACAO = "#257de0", "#f47230"  # paleta validada (dataviz), ordem fixa
TEXTO, TEXTO_SECUNDARIO, GRADE = "#191919", "#666666", "#e6e6e6"


# ---------------------------------------------------------------------------------------------
# Cadastro das universidades
# ---------------------------------------------------------------------------------------------
def nome_curto(nome: str) -> str:
    """Encurta o nome do SIAFI para os gráficos (ex.: UNIVERSIDADE FEDERAL DE ALAGOAS -> Alagoas)."""
    s = nome.upper().strip()
    s = re.sub(r"^(FUNDACAO |FUND\.|FUN\.)", "", s)
    s = re.sub(r"^(UNIVERSIDADE FEDERAL |UNIVERSIDADE FED\. ?|UNIVERS\. FEDERAL |UNIV\.FED\.|UNIVERSIDADE |UNIV\.)", "", s)
    s = re.sub(r"^(DO |DA |DE |DOS |DAS )", "", s)
    s = s.replace(" - FURG", "")
    return " ".join(p.lower() if p in {"DO", "DA", "DE", "DOS", "DAS", "E"} else p.capitalize()
                    for p in s.split())


# Nomes curtos ajustados à mão quando a abreviação do SIAFI fica ilegível (só nos gráficos)
NOMES_CURTOS_AJUSTADOS = {
    26264: "Rural do Semi-Arido (RN)",
    26267: "Integracao Latino-Americana",
    26283: "Mato Grosso do Sul",
    26284: "Ciencias da Saude de Porto Alegre",
    26285: "Sao Joao del-Rei",
    26352: "ABC",
    26442: "Integracao Lusofonia Afro-Brasileira",
}


def cadastro(orgaos: pd.DataFrame) -> pd.DataFrame:
    c = orgaos.rename(columns={"nome_orgao": "nome"}).copy()
    c["nome_curto"] = c["nome"].map(nome_curto)
    ajustes = c["cod_orgao"].map(NOMES_CURTOS_AJUSTADOS)
    c["nome_curto"] = ajustes.fillna(c["nome_curto"])
    c["tipo"] = np.where(c["cod_orgao"].isin(UNIVERSIDADES_FUNDACOES), "Fundação", "Autarquia")
    c["grupo"] = np.select(
        [c["cod_orgao"] == UFNT, c["cod_orgao"].isin(UNIVERSIDADES_NOVAS), c["tipo"] == "Fundação"],
        ["UFNT (fora da análise principal, D29)", "Nova (dados a partir de 2020)", "Fundação (D51)"],
        default="Autarquia antiga")
    return c[["cod_orgao", "nome", "nome_curto", "tipo", "grupo"]]


# ---------------------------------------------------------------------------------------------
# Tabelas
# ---------------------------------------------------------------------------------------------
def tabela_universidade_ano(mov: pd.DataFrame, sal: pd.DataFrame, cad: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por universidade e ano: balanço no fim do exercício, VPD, VPA e contagens."""
    chave = ["ano", "cod_orgao"]
    fim = sal[sal["mes"] == 13]
    bal = (fim.assign(grupo=fim["cod_conta"].str[:2])
           .pivot_table(index=chave, columns="grupo", values="saldo", aggfunc="sum", fill_value=0.0))
    t = pd.DataFrame(index=bal.index)
    for nome, grupo in [("ativo_circulante", "11"), ("ativo_nao_circulante", "12"), ("passivo_circulante", "21"),
                        ("passivo_nao_circulante", "22"), ("patrimonio_liquido", "23")]:
        t[nome] = bal[grupo] if grupo in bal.columns else 0.0
    t["ativo"] = t["ativo_circulante"] + t["ativo_nao_circulante"]
    passivo_pl = t["passivo_circulante"] + t["passivo_nao_circulante"] + t["patrimonio_liquido"]
    if (t["ativo"] - passivo_pl).abs().max() > 1.0:
        raise RuntimeError("Ativo diferente de Passivo + PL no fim do exercício. Confira a etapa 1.")

    fluxo = mov[mov["mes"].between(1, 12)]
    classe = fluxo["cod_conta"].str[0]
    t["vpd"] = fluxo[classe == "3"].groupby(chave)["mov"].sum()
    t["vpa"] = fluxo[classe == "4"].groupby(chave)["mov"].sum()
    t = t.fillna({"vpd": 0.0, "vpa": 0.0})
    t["resultado"] = t["vpa"] - t["vpd"]
    t[MEDIDAS_VALOR] = (t[MEDIDAS_VALOR] / MILHAO).round(2)

    contagens = mov.groupby(chave).agg(n_ugs=("cod_ug", "nunique"), n_contas=("cod_conta", "nunique"),
                                       n_linhas=("mov", "size"))
    t = t.join(contagens, how="outer").reset_index()
    t = t.merge(cad, on="cod_orgao", how="left")
    t["exercicio_parcial"] = t["cod_orgao"].isin(UNIVERSIDADES_NOVAS) & (t["ano"] == ANO_PRIMEIRO_EXERCICIO_NOVAS)
    colunas = ["ano", "cod_orgao", "nome", "tipo", "grupo", "exercicio_parcial"] + MEDIDAS_VALOR + MEDIDAS_CONTAGEM
    return t[colunas].sort_values(["ano", "cod_orgao"]).reset_index(drop=True)


def estatisticas_por_ano(tab: pd.DataFrame) -> pd.DataFrame:
    """
    Estatísticas de cada medida por ano, para todas, autarquias e fundações. Ficam fora os
    exercícios parciais e a UFNT, que está fora da análise principal (D29).
    """
    base = tab[~tab["exercicio_parcial"] & (tab["cod_orgao"] != UFNT)]
    recortes = {"Todas": base, "Autarquias": base[base["tipo"] == "Autarquia"],
                "Fundações": base[base["tipo"] == "Fundação"]}
    linhas = []
    for recorte, dados in recortes.items():
        for (ano, medida), serie in dados.melt(["ano"], MEDIDAS_VALOR + MEDIDAS_CONTAGEM, "medida").groupby(["ano", "medida"])["value"]:
            media = serie.mean()
            linhas.append({
                "ano": ano, "recorte": recorte, "medida": medida, "n": int(serie.count()),
                "media": media, "mediana": serie.median(), "q1": serie.quantile(0.25),
                "q3": serie.quantile(0.75), "minimo": serie.min(), "maximo": serie.max(),
                "desvio_padrao": serie.std(), "cv": serie.std() / media if media else np.nan,
            })
    ordem = {m: i for i, m in enumerate(MEDIDAS_VALOR + MEDIDAS_CONTAGEM)}
    est = pd.DataFrame(linhas)
    est = est.sort_values(["medida", "recorte", "ano"], key=lambda s: s.map(ordem) if s.name == "medida" else s)
    return est.round(4).reset_index(drop=True)


def composicao(mov: pd.DataFrame, tab: pd.DataFrame, classe: str, nomes: dict[str, str]) -> pd.DataFrame:
    """Participação (%) de cada grupo de contas na VPD (classe 3) ou na VPA (classe 4) de cada universidade e ano."""
    chave = ["ano", "cod_orgao"]
    fluxo = mov[mov["mes"].between(1, 12) & (mov["cod_conta"].str[0] == classe)]
    valores = (fluxo.assign(grupo=fluxo["cod_conta"].str[:2])
               .pivot_table(index=chave, columns="grupo", values="mov", aggfunc="sum", fill_value=0.0))
    valores = valores.reindex(columns=list(nomes), fill_value=0.0)
    total = valores.sum(axis=1)
    parte = valores.div(total.where(total != 0), axis=0).mul(100).round(2)
    parte.columns = [f"{g[0]}.{g[1]} {nomes[g]} (%)" for g in parte.columns]
    parte.insert(0, f"total_classe_{classe}_milhoes", (total / MILHAO).round(2))
    parte = parte.reset_index()
    return tab[["ano", "cod_orgao", "nome", "tipo"]].merge(parte, on=chave, how="left")


def composicao_balanco(tab: pd.DataFrame) -> pd.DataFrame:
    c = tab[["ano", "cod_orgao", "nome", "tipo", "ativo"]].copy()
    for nome in ["ativo_circulante", "ativo_nao_circulante"]:
        c[f"{nome} (% do ativo)"] = (tab[nome] / tab["ativo"].where(tab["ativo"] != 0) * 100).round(2)
    for nome in ["passivo_circulante", "passivo_nao_circulante", "patrimonio_liquido"]:
        c[f"{nome} (% do passivo + PL)"] = (tab[nome] / tab["ativo"].where(tab["ativo"] != 0) * 100).round(2)
    return c


def fora_do_comum(tab: pd.DataFrame) -> pd.DataFrame:
    """
    Universidade e ano em que VPD, VPA ou ativo ficam acima do dobro ou abaixo da metade da mediana
    dos outros anos da mesma universidade (mesmo critério do diagnóstico 4). Exercícios parciais
    não entram na mediana de referência.
    """
    linhas = []
    for medida in ["vpd", "vpa", "ativo"]:
        for orgao, dados in tab.groupby("cod_orgao"):
            for _, r in dados.iterrows():
                outros = dados[(dados["ano"] != r["ano"]) & ~dados["exercicio_parcial"]][medida]
                if len(outros) < 2:
                    continue
                mediana = outros.median()
                razao = r[medida] / mediana if mediana else np.nan
                if pd.notna(razao) and (razao > LIMITE_FORA_DO_COMUM or razao < 1 / LIMITE_FORA_DO_COMUM):
                    obs = ""
                    if r["exercicio_parcial"]:
                        obs = "Primeiro exercício, parcial (D28)"
                    elif orgao == UFNT:
                        obs = "UFNT: implantação prolongada (D29)"
                    linhas.append({"ano": r["ano"], "cod_orgao": orgao, "nome": r["nome"], "tipo": r["tipo"],
                                   "medida": medida, "valor_milhoes": r[medida],
                                   "mediana_outros_anos_milhoes": round(mediana, 2),
                                   "razao": round(razao, 2), "observacao": obs})
    colunas = ["ano", "cod_orgao", "nome", "tipo", "medida", "valor_milhoes",
               "mediana_outros_anos_milhoes", "razao", "observacao"]
    return pd.DataFrame(linhas, columns=colunas).sort_values(["medida", "cod_orgao", "ano"]).reset_index(drop=True)


# ---------------------------------------------------------------------------------------------
# Gráficos
# ---------------------------------------------------------------------------------------------
def _estilo(ax) -> None:
    for lado in ["top", "right", "left"]:
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color(GRADE)
    ax.tick_params(colors=TEXTO_SECUNDARIO, labelsize=8, length=0)


def grafico_porte(tab: pd.DataFrame, cad: pd.DataFrame, ano: int, destino: Path) -> None:
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    d = tab[tab["ano"] == ano].merge(cad[["cod_orgao", "nome_curto"]], on="cod_orgao").sort_values("vpd")
    fig, ax = plt.subplots(figsize=(8, 13), dpi=150)
    cores = np.where(d["tipo"] == "Fundação", COR_FUNDACAO, COR_AUTARQUIA)
    ax.barh(d["nome_curto"], d["vpd"] / 1000, color=cores, height=0.72, edgecolor="white", linewidth=0.6)
    ax.xaxis.grid(True, color=GRADE, linewidth=0.6)
    ax.set_axisbelow(True)
    _estilo(ax)
    ax.tick_params(axis="y", labelsize=6.5, colors=TEXTO)
    ax.set_ylim(-0.7, len(d) - 0.3)
    ax.set_xlabel("VPD do exercício (R$ bilhões, valores nominais)", color=TEXTO_SECUNDARIO, fontsize=8)
    ax.set_title(f"Porte das {len(d)} universidades pela VPD de {ano}", loc="left", color=TEXTO, fontsize=11,
                 fontweight="bold", pad=24)
    ax.legend(handles=[Patch(color=COR_AUTARQUIA, label="Autarquia"), Patch(color=COR_FUNDACAO, label="Fundação")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=8, labelcolor=TEXTO)
    fig.tight_layout()
    fig.savefig(destino, facecolor="white")
    plt.close(fig)


def grafico_evolucao(est: pd.DataFrame, destino: Path) -> None:
    import matplotlib.pyplot as plt

    d = est[(est["medida"] == "vpd") & est["recorte"].isin(["Autarquias", "Fundações"])]
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
    for recorte, cor, desloc in [("Autarquias", COR_AUTARQUIA, -0.12), ("Fundações", COR_FUNDACAO, 0.12)]:
        s = d[d["recorte"] == recorte].sort_values("ano")
        x = s["ano"] + desloc
        med, q1, q3 = s["mediana"] / 1000, s["q1"] / 1000, s["q3"] / 1000
        ax.errorbar(x, med, yerr=[med - q1, q3 - med], fmt="o", color=cor, ecolor=cor, elinewidth=2,
                    capsize=0, markersize=5, markeredgecolor="white", markeredgewidth=1,
                    label=recorte)
    ax.set_xticks(sorted(d["ano"].unique()))
    ax.yaxis.grid(True, color=GRADE, linewidth=0.6)
    ax.set_axisbelow(True)
    _estilo(ax)
    ax.set_ylabel("VPD (R$ bilhões, valores nominais)", color=TEXTO_SECUNDARIO, fontsize=8)
    ax.set_ylim(bottom=0)
    ax.set_title("VPD das universidades por ano", loc="left", color=TEXTO, fontsize=11, fontweight="bold", pad=34)
    ax.text(0, 1.035, "Ponto: mediana. Barra: do 1º ao 3º quartil. Sem exercícios parciais e sem a UFNT.",
            transform=ax.transAxes, color=TEXTO_SECUNDARIO, fontsize=7.5, va="bottom")
    ax.legend(loc="lower right", bbox_to_anchor=(1, 1.02), ncol=2, frameon=False, fontsize=8, labelcolor=TEXTO)
    fig.tight_layout()
    fig.savefig(destino, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------------------------
# Gravação
# ---------------------------------------------------------------------------------------------
def _leiame(tab: pd.DataFrame) -> pd.DataFrame:
    anos = f"{tab['ano'].min()} a {tab['ano'].max()}"
    linhas = [
        ("Fonte", f"Base consolidada da etapa 1 ({PASTA_BASE}), {tab['cod_orgao'].nunique()} universidades, {anos}. Gerado em {date.today():%d/%m/%Y} por src/descricao.py."),
        ("Valores", "R$ milhões, nominais, sem correção pela inflação. Sinal do SIAFI: ativo, passivo, PL, VPD e VPA positivos."),
        ("Universidade_ano", "Uma linha por universidade e ano. Balanço: saldos no fim do exercício (mês 13). VPD e VPA: movimento dos meses 1 a 12 (D25). Resultado = VPA - VPD."),
        ("Contagens", "n_ugs: UGs com movimento no ano; n_contas: contas com movimento no ano (classes 1, 2, 3, 4, 6 e 8); n_linhas: linhas da base com movimento (mês, UG, conta, GND e elemento), que não são lançamentos individuais."),
        ("exercicio_parcial", "Primeiro exercício das 6 universidades novas (2020), sem saldo de abertura (D28). Fica fora das estatísticas e da mediana de referência."),
        ("Estatisticas_ano", "Estatísticas de cada medida por ano, para todas as universidades, autarquias e fundações, sem os exercícios parciais e sem a UFNT (fora da análise principal, D29). cv = desvio-padrão / média."),
        ("Composicao_VPD e Composicao_VPA", "Participação (%) de cada grupo de contas (2 primeiros dígitos do PCASP) no total da classe."),
        ("Composicao_balanco", "Participação (%) do ativo circulante e não circulante no ativo, e do passivo circulante, não circulante e PL no total do passivo + PL."),
        ("Fora_do_comum", f"VPD, VPA ou ativo acima de {LIMITE_FORA_DO_COMUM:g} vezes ou abaixo de 1/{LIMITE_FORA_DO_COMUM:g} da mediana dos outros anos da mesma universidade (critério do diagnóstico 4). É um ponto a examinar, e não um erro."),
        ("Universidades", "Código, nome no SIAFI, nome curto usado nos gráficos, tipo (autarquia ou fundação) e grupo."),
        ("Graficos", "Oito gráficos nativos do Excel, cada um ao lado da tabela com os seus dados. As células das tabelas são fórmulas que apontam para as outras abas: porte, medianas da VPD e do ativo por ano, composição da VPD, da VPA e do balanço, ativo contra VPD e pontos fora do comum por ano. Grupos de composição com mediana abaixo de 0,5% ficam de fora dos gráficos 4 e 5."),
    ]
    return pd.DataFrame(linhas, columns=["item", "descricao"])


def _formatar(caminho: Path, resultado: dict[str, pd.DataFrame] | None = None) -> None:
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter

    livro = load_workbook(caminho)
    for planilha in livro.worksheets:
        planilha.freeze_panes = "A2"
        if planilha.title != "LEIAME":
            planilha.auto_filter.ref = planilha.dimensions
        for i, coluna in enumerate(planilha.iter_cols(min_row=1, max_row=min(planilha.max_row, 200)), start=1):
            largura = max(len(str(c.value)) if c.value is not None else 0 for c in coluna)
            planilha.column_dimensions[get_column_letter(i)].width = min(max(10, largura + 2), 60 if planilha.title != "LEIAME" else 140)
    if resultado is not None:
        _aba_graficos(livro, resultado)
    livro.save(caminho)


# ---------------------------------------------------------------------------------------------
# Aba Gráficos do Excel: gráficos nativos, cada um ao lado da tabela com os seus dados
# ---------------------------------------------------------------------------------------------
COR_TODAS = "8C8C8C"                                      # referência neutra (todas as universidades)
CORES_MEDIDAS = {"vpd": "00B894", "vpa": "6A4CE2", "ativo": "F2A600"}  # paleta validada (dataviz)
LIMITE_COMPOSICAO = 0.5                                   # grupos com mediana abaixo de 0,5% ficam de fora


def _tabelas_graficos(resultado: dict[str, pd.DataFrame]) -> dict[str, dict]:
    """
    Monta as tabelas que alimentam os gráficos da aba Graficos. Cada célula é uma fórmula que
    aponta para as abas de origem (rastreabilidade): referência direta quando o valor já existe
    noutra aba, e fórmula de cálculo (mediana, contagem) quando o valor é um resumo.
    """
    from openpyxl.utils import get_column_letter

    tab, est, cad = resultado["Universidade_ano"], resultado["Estatisticas_ano"], resultado["Universidades"]
    ultimo = int(tab["ano"].max())

    def letra(df: pd.DataFrame, coluna: str) -> str:
        return get_column_letter(list(df.columns).index(coluna) + 1)

    def linhas_por(df: pd.DataFrame, colunas: list[str]) -> dict:
        return {tuple(r): i + 2 for i, r in enumerate(df[colunas].itertuples(index=False, name=None))}

    lin_tab = linhas_por(tab, ["ano", "cod_orgao"])
    lin_cad = {c: i + 2 for i, c in enumerate(cad["cod_orgao"])}
    lin_est = linhas_por(est, ["ano", "recorte", "medida"])
    T = "Universidade_ano"
    tabelas: dict[str, dict] = {}

    # 1. Porte: VPD do último ano de cada universidade, em ordem crescente (a maior fica no topo do gráfico)
    porte = tab[tab["ano"] == ultimo].sort_values("vpd")
    linhas = []
    for k, r in enumerate(porte.itertuples(), start=1):
        lt, lc = lin_tab[(ultimo, r.cod_orgao)], lin_cad[r.cod_orgao]
        linhas.append([f"=Universidades!{letra(cad, 'nome_curto')}{lc}", f"={T}!{letra(tab, 'tipo')}{lt}",
                       f"={T}!{letra(tab, 'vpd')}{lt}",
                       '=IF(B{r}="Autarquia",C{r},"")', '=IF(B{r}="Fundação",C{r},"")'])
    tabelas["porte"] = {"titulo": f"1. Porte das universidades: VPD de {ultimo} (R$ milhões)",
                        "cabecalho": ["Universidade", "Tipo", "VPD", "Autarquia", "Fundação"],
                        "linhas": linhas, "dados": (4, 5)}

    # 2 e 3. Medianas por ano: referência às células da aba Estatisticas_ano
    col_med = letra(est, "mediana")
    for chave, medida, titulo in [("vpd_ano", "vpd", "2. Mediana da VPD por ano (R$ milhões)"),
                                  ("ativo_ano", "ativo", "3. Mediana do ativo no fim do exercício, por ano (R$ milhões)")]:
        linhas = []
        for ano in sorted(est["ano"].unique()):
            linhas.append([int(ano)] + [f"=Estatisticas_ano!{col_med}{lin_est[(ano, rec, medida)]}"
                                        for rec in ["Autarquias", "Fundações", "Todas"]])
        tabelas[chave] = {"titulo": titulo, "cabecalho": ["Ano", "Autarquias", "Fundações", "Todas"],
                          "linhas": linhas, "dados": (2, 4)}

    # 4 a 6. Composição: mediana das participações no último ano, calculada por fórmula sobre a aba de origem
    base_ultimo = tab[(tab["ano"] == ultimo) & ~tab["exercicio_parcial"] & (tab["cod_orgao"] != UFNT)]
    for chave, aba, titulo, filtro in [
            ("comp_vpd", "Composicao_VPD", f"4. Composição da VPD em {ultimo}: mediana da participação de cada grupo (%)", True),
            ("comp_vpa", "Composicao_VPA", f"5. Composição da VPA em {ultimo}: mediana da participação de cada grupo (%)", True),
            ("comp_balanco", "Composicao_balanco", f"6. Composição do balanço em {ultimo}: mediana da participação (%)", False)]:
        comp = resultado[aba]
        n = len(comp) + 1
        colunas = [c for c in comp.columns if "(%" in c]
        sub = comp[comp["ano"] == ultimo].merge(base_ultimo[["cod_orgao"]], on="cod_orgao")
        medianas = sub.groupby("tipo")[colunas].median()
        if filtro:  # grupos com peso típico abaixo do limite ficam de fora do gráfico
            colunas = [c for c in colunas if medianas[c].max() >= LIMITE_COMPOSICAO]
        A, B, D = letra(comp, "ano"), letra(comp, "cod_orgao"), letra(comp, "tipo")
        linhas = []
        for c in colunas:
            x = letra(comp, c)
            linha = [f"={aba}!{x}$1"]
            for tipo in ["Autarquia", "Fundação"]:
                linha.append(("array",
                              f'=MEDIAN(IF(({aba}!${A}$2:${A}${n}={ultimo})*({aba}!${D}$2:${D}${n}="{tipo}")'
                              f'*({aba}!${B}$2:${B}${n}<>{UFNT})*({aba}!{x}$2:{x}${n}<>""),{aba}!{x}$2:{x}${n}))'))
            linhas.append(linha)
        tabelas[chave] = {"titulo": titulo, "cabecalho": ["Item" if chave == "comp_balanco" else "Grupo", "Autarquias", "Fundações"],
                          "linhas": linhas, "dados": (2, 3)}

    # 7. Ativo e VPD de cada universidade no último ano: referências à aba Universidade_ano
    disp = base_ultimo.sort_values(["tipo", "ativo"])
    linhas, tipos = [], []
    for r in disp.itertuples():
        lt, lc = lin_tab[(ultimo, r.cod_orgao)], lin_cad[r.cod_orgao]
        linhas.append([f"=Universidades!{letra(cad, 'nome_curto')}{lc}", f"={T}!{letra(tab, 'tipo')}{lt}",
                       f"={T}!{letra(tab, 'ativo')}{lt}", f"={T}!{letra(tab, 'vpd')}{lt}"])
        tipos.append(r.tipo)
    tabelas["dispersao"] = {"titulo": f"7. Ativo e VPD de cada universidade em {ultimo} (R$ milhões)",
                            "cabecalho": ["Universidade", "Tipo", "Ativo", "VPD"],
                            "linhas": linhas, "dados": (3, 4), "tipos": tipos}

    # 8. Pontos fora do comum sem explicação registrada: contagem sobre a aba Fora_do_comum
    fora = resultado["Fora_do_comum"]
    n = max(len(fora) + 1, 2)
    A, E, I = letra(fora, "ano"), letra(fora, "medida"), letra(fora, "observacao")
    linhas = []
    for ano in sorted(tab["ano"].unique()):
        linhas.append([int(ano)] + [
            f'=COUNTIFS(Fora_do_comum!${A}$2:${A}${n},$A{{r}},Fora_do_comum!${E}$2:${E}${n},"{m}",'
            f'Fora_do_comum!${I}$2:${I}${n},"")' for m in ["vpd", "vpa", "ativo"]])
    tabelas["fora"] = {"titulo": "8. Pontos fora do comum sem explicação registrada, por ano (número de universidades)",
                       "cabecalho": ["Ano", "VPD", "VPA", "Ativo"], "linhas": linhas, "dados": (2, 4)}
    return tabelas


def _aba_graficos(livro, resultado: dict[str, pd.DataFrame]) -> None:
    from openpyxl.chart import BarChart, LineChart, Reference, ScatterChart, Series
    from openpyxl.chart.shapes import GraphicalProperties
    from openpyxl.drawing.line import LineProperties
    from openpyxl.styles import Font
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.properties import CalcProperties
    from openpyxl.worksheet.formula import ArrayFormula

    if "Graficos" in livro.sheetnames:
        del livro["Graficos"]
    aba = livro.create_sheet("Graficos")
    aba.sheet_view.showGridLines = False
    aba["A1"] = "Gráficos da análise descritiva"
    aba["A1"].font = Font(bold=True, size=14)
    aba["A2"] = ("Cada gráfico tem ao lado a tabela com os seus dados. As células da tabela são fórmulas que apontam "
                 "para as outras abas: clique numa célula para ver de onde vem o valor. Valores nominais. Sem os "
                 "exercícios parciais e sem a UFNT, salvo no gráfico 1, que mostra todas as universidades do último ano.")
    aba["A2"].font = Font(italic=True, color="666666")
    for coluna, largura in zip("ABCDE", [38, 12, 12, 12, 12]):
        aba.column_dimensions[coluna].width = largura
    # As fórmulas não têm valor guardado: o Excel calcula tudo ao abrir o arquivo
    livro.calculation = CalcProperties(fullCalcOnLoad=True)

    def grade(eixo) -> None:
        eixo.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E6E6E6"))

    def cor_barra(serie, cor: str) -> None:
        serie.graphicalProperties.solidFill = cor
        serie.graphicalProperties.line.solidFill = cor

    azul, laranja, cinza = COR_AUTARQUIA[1:].upper(), COR_FUNDACAO[1:].upper(), COR_TODAS
    linha = 4
    for chave, t in _tabelas_graficos(resultado).items():
        aba.cell(row=linha, column=1, value=t["titulo"]).font = Font(bold=True, size=11)
        inicio = linha + 1
        for j, nome in enumerate(t["cabecalho"], start=1):
            aba.cell(row=inicio, column=j, value=nome).font = Font(bold=True)
        for i, registro in enumerate(t["linhas"], start=inicio + 1):
            for j, valor in enumerate(registro, start=1):
                celula = aba.cell(row=i, column=j)
                if isinstance(valor, tuple):  # fórmula matricial (mediana com filtro)
                    celula.value = ArrayFormula(celula.coordinate, valor[1])
                elif isinstance(valor, str) and valor.startswith("="):
                    celula.value = valor.replace("{r}", str(i))
                else:
                    celula.value = valor
                if j > 1 and t["cabecalho"][j - 1] != "Tipo":
                    celula.number_format = "0" if chave == "fora" else "#,##0.0"
        fim = inicio + len(t["linhas"])
        primeira, ultima = t["dados"]
        cats = Reference(aba, min_col=1, min_row=inicio + 1, max_row=fim)

        if chave == "porte":
            g = BarChart(grouping="clustered", overlap=100, gapWidth=40)
            g.type = "bar"  # barras horizontais
            g.add_data(Reference(aba, min_col=primeira, max_col=ultima, min_row=inicio, max_row=fim), titles_from_data=True)
            g.set_categories(cats)
            cor_barra(g.series[0], azul)
            cor_barra(g.series[1], laranja)
            g.x_axis.tickLblPos = "low"
            g.y_axis.title = "R$ milhões"
            g.height, g.width = 32, 18
        elif chave in ("vpd_ano", "ativo_ano"):
            g = LineChart()
            g.add_data(Reference(aba, min_col=primeira, max_col=ultima, min_row=inicio, max_row=fim), titles_from_data=True)
            g.set_categories(cats)
            for serie, cor in zip(g.series, [azul, laranja, cinza]):
                serie.graphicalProperties.line.solidFill = cor
                serie.graphicalProperties.line.width = 25400  # 2 pt
                serie.marker.symbol = "circle"
                serie.marker.size = 6
                serie.marker.graphicalProperties.solidFill = cor
                serie.marker.graphicalProperties.line.solidFill = "FFFFFF"
                serie.smooth = False
            g.series[2].graphicalProperties.line.dashStyle = "dash"
            g.y_axis.title = "R$ milhões"
            g.y_axis.scaling.min = 0
            g.height, g.width = 8.5, 18
        elif chave in ("comp_vpd", "comp_vpa", "comp_balanco"):
            g = BarChart(grouping="clustered", gapWidth=60, overlap=-10)
            g.type = "bar"
            g.add_data(Reference(aba, min_col=primeira, max_col=ultima, min_row=inicio, max_row=fim), titles_from_data=True)
            g.set_categories(cats)
            cor_barra(g.series[0], azul)
            cor_barra(g.series[1], laranja)
            g.x_axis.scaling.orientation = "maxMin"  # primeiro grupo no topo
            g.y_axis.title = "%"
            g.height, g.width = max(7.5, 1.2 * len(t["linhas"]) + 3), 18
        elif chave == "dispersao":
            g = ScatterChart()
            g.style = 13
            for tipo, cor in [("Autarquia", azul), ("Fundação", laranja)]:
                linhas = [inicio + 1 + i for i, x in enumerate(t["tipos"]) if x == tipo]
                if not linhas:
                    continue
                x = Reference(aba, min_col=primeira, min_row=min(linhas), max_row=max(linhas))
                y = Reference(aba, min_col=ultima, min_row=min(linhas), max_row=max(linhas))
                serie = Series(y, x, title=f"{tipo}s")
                serie.marker.symbol = "circle"
                serie.marker.size = 7
                serie.marker.graphicalProperties.solidFill = cor
                serie.marker.graphicalProperties.line.solidFill = "FFFFFF"
                serie.graphicalProperties.line.noFill = True
                g.series.append(serie)
            g.x_axis.title = "Ativo (R$ milhões)"
            g.y_axis.title = "VPD (R$ milhões)"
            g.x_axis.number_format = "#,##0"
            if g.x_axis.majorGridlines is not None:
                grade(g.x_axis)
            g.height, g.width = 10, 18
        else:  # fora do comum
            g = BarChart(grouping="clustered", gapWidth=60, overlap=-10)
            g.type = "col"
            g.add_data(Reference(aba, min_col=primeira, max_col=ultima, min_row=inicio, max_row=fim), titles_from_data=True)
            g.set_categories(cats)
            for serie, cor in zip(g.series, CORES_MEDIDAS.values()):
                cor_barra(serie, cor)
            g.y_axis.title = "Universidades"
            g.y_axis.majorUnit = 1
            g.height, g.width = 8.5, 18

        g.title = None
        g.x_axis.delete = False
        g.y_axis.delete = False
        g.legend.position = "t"
        g.y_axis.number_format = "#,##0"
        if g.y_axis.majorGridlines is not None:
            grade(g.y_axis)
        aba.add_chart(g, f"{get_column_letter(len(t['cabecalho']) + 2)}{linha}")
        altura_linhas = int(g.height / 0.53) + 2  # ~0,53 cm por linha
        linha = max(fim + 3, linha + altura_linhas)


def gerar_descricao(pasta_base: str | Path = PASTA_BASE, pasta_saida: str | Path = PASTA_SAIDA) -> dict[str, pd.DataFrame]:
    pasta_base, pasta_saida = Path(pasta_base), Path(pasta_saida)
    mov, sal = carregar_base(pasta_base)
    orgaos = pd.read_excel(pasta_base / "dimensoes.xlsx", sheet_name="orgaos")
    cad = cadastro(orgaos)
    tab = tabela_universidade_ano(mov, sal, cad)
    resultado = {
        "LEIAME": _leiame(tab),
        "Universidade_ano": tab,
        "Estatisticas_ano": estatisticas_por_ano(tab),
        "Composicao_VPD": composicao(mov, tab, "3", GRUPOS_VPD),
        "Composicao_VPA": composicao(mov, tab, "4", GRUPOS_VPA),
        "Composicao_balanco": composicao_balanco(tab),
        "Fora_do_comum": fora_do_comum(tab),
        "Universidades": cad,
    }
    pasta_saida.mkdir(parents=True, exist_ok=True)
    (pasta_saida / "graficos").mkdir(exist_ok=True)
    destino = pasta_saida / "descricao_base.xlsx"
    with pd.ExcelWriter(destino) as w:
        for nome, tabela in resultado.items():
            tabela.to_excel(w, sheet_name=nome, index=False)
    _formatar(destino, resultado)
    ultimo_ano = int(tab["ano"].max())
    grafico_porte(tab, cad, ultimo_ano, pasta_saida / "graficos" / f"porte_vpd_{ultimo_ano}.png")
    grafico_evolucao(resultado["Estatisticas_ano"], pasta_saida / "graficos" / "evolucao_vpd.png")
    print(f"Gravado: {destino.resolve()}")
    print(f"Gráficos: {(pasta_saida / 'graficos').resolve()}")
    return resultado


def main() -> None:
    parser = argparse.ArgumentParser(description="Análise descritiva da base consolidada.")
    parser.add_argument("--base", default=str(PASTA_BASE), help="Pasta da base consolidada")
    parser.add_argument("--saida", default=str(PASTA_SAIDA), help="Pasta onde os resultados serão gravados")
    args = parser.parse_args()
    gerar_descricao(args.base, args.saida)


if __name__ == "__main__":
    main()
