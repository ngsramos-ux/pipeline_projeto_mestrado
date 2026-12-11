"""
Leitura dos arquivos brutos extraídos do Tesouro Gerencial.

Os dados brutos ficam em duas pastas, uma por extração:
    00_extracao/dados_brutos             45 universidades autarquias (extracao_mestrado_v2.sql)
    00_extracao/dados_brutos_fundacoes   24 universidades fundações (extracao_fundacoes.sql, D51)

Em cada pasta, cada arquivo traz um ano: um CSV, ou o mesmo CSV compactado em zip. Quando os
dois existem para o mesmo ano, o zip é usado, porque é ele que vai para o GitHub. O ano é lido
do nome do arquivo. Um mesmo ano é a junção dos arquivos daquele ano nas duas pastas.
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

import pandas as pd

# Colunas usadas no pipeline e o nome que recebem depois da leitura
COLUNAS_DADOS = {
    "ID_ANO_LANC": "ano",
    "ID_MES_LANC": "mes",
    "ID_ORGAO": "cod_orgao",
    "ID_UG_EXEC": "cod_ug",
    "ID_CONTA_CONTABIL": "cod_conta",
    "ID_GRUPO_DESPESA_NADE": "cod_gnd",
    "ID_ELEMENTO_DESPESA_NADE": "cod_elemento",
    "MOVIMLQUIDONOMSRCONTACONTBIL": "mov",
}
# Colunas de nomes, usadas só para montar as tabelas de nomes (dimensões)
COLUNAS_NOMES = {
    "NO_ORGAO": "nome_orgao",
    "NO_UG": "nome_ug",
    "NO_CONTA_CONTABIL": "nome_conta",
}
COLUNAS_INTEIRAS = ["ano", "mes", "cod_orgao", "cod_ug", "cod_gnd", "cod_elemento"]

# Pastas dos dados brutos, relativas à raiz do repositório
PASTAS_BRUTOS = ["00_extracao/dados_brutos", "00_extracao/dados_brutos_fundacoes"]


def listar_arquivos(pasta: str | Path) -> dict[int, Path]:
    """Retorna {ano: caminho} para os arquivos da pasta. O ano é o último grupo de 4 dígitos do nome."""
    pasta = Path(pasta)
    if not pasta.is_dir():
        raise FileNotFoundError(f"Pasta não encontrada: {pasta.resolve()}")
    encontrados: dict[int, Path] = {}
    for caminho in sorted(pasta.iterdir()):
        if caminho.suffix.lower() not in (".csv", ".zip"):
            continue
        anos = re.findall(r"(20\d{2})", caminho.stem)
        if not anos:
            continue
        ano = int(anos[-1])
        # Se houver CSV e zip do mesmo ano, fica o zip
        if ano in encontrados and encontrados[ano].suffix.lower() == ".zip":
            continue
        encontrados[ano] = caminho
    if not encontrados:
        raise FileNotFoundError(f"Nenhum arquivo .csv ou .zip com ano no nome em {pasta.resolve()}")
    return dict(sorted(encontrados.items()))


def _abrir_binario(caminho: Path):
    """Abre o CSV em modo binário, de dentro do zip quando for o caso."""
    if caminho.suffix.lower() == ".zip":
        arquivo_zip = zipfile.ZipFile(caminho)
        csvs = [n for n in arquivo_zip.namelist() if n.lower().endswith(".csv")]
        if len(csvs) != 1:
            raise ValueError(f"{caminho.name}: o zip deve conter exatamente um CSV (encontrados: {csvs})")
        return arquivo_zip.open(csvs[0])
    return open(caminho, "rb")


def _detectar_formato(caminho: Path) -> tuple[str, str]:
    """Lê o início do arquivo e devolve (codificação, separador)."""
    with _abrir_binario(caminho) as f:
        amostra = f.read(5_000_000)  # 5 MB: acentos podem aparecer só nos nomes, longe do cabeçalho
    primeira = amostra.split(b"\n", 1)[0]
    try:
        amostra.decode("utf-8-sig")
        codificacao = "utf-8-sig"
    except UnicodeDecodeError as erro:
        # Um caractere UTF-8 cortado no fim da amostra não indica outra codificação
        codificacao = "utf-8-sig" if erro.start >= len(amostra) - 3 else "latin1"
    texto = primeira.decode(codificacao if codificacao != "utf-8-sig" else "utf-8-sig", errors="replace")
    separador = ";" if texto.count(";") > texto.count(",") else ","
    return codificacao, separador


def ler_cabecalho(caminho: str | Path) -> list[str]:
    caminho = Path(caminho)
    codificacao, separador = _detectar_formato(caminho)
    with _abrir_binario(caminho) as f:
        return pd.read_csv(f, sep=separador, encoding=codificacao, nrows=0).columns.tolist()


def _para_numero(serie: pd.Series, separador: str) -> pd.Series:
    """Converte o valor do movimento para número. No formato com ';' usa vírgula decimal."""
    if separador == ";":
        serie = (serie.astype(str).str.strip()
                 .str.replace(".", "", regex=False)
                 .str.replace(",", ".", regex=False))
    return pd.to_numeric(serie, errors="coerce")


def ler_ano(caminho: str | Path, com_nomes: bool = False) -> pd.DataFrame:
    """
    Lê um arquivo anual e devolve as colunas do pipeline com nomes curtos.

    Valores que não puderem ser convertidos ficam como ausentes (NaN). A conferência
    de qualidade conta esses casos; a leitura não descarta nenhuma linha.
    """
    caminho = Path(caminho)
    codificacao, separador = _detectar_formato(caminho)
    colunas = dict(COLUNAS_DADOS)
    if com_nomes:
        colunas.update(COLUNAS_NOMES)
    with _abrir_binario(caminho) as f:
        df = pd.read_csv(
            f,
            sep=separador,
            encoding=codificacao,
            usecols=list(colunas),
            dtype=str,
            low_memory=False,
        )
    df = df.rename(columns=colunas)
    for coluna in COLUNAS_INTEIRAS:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
    df["mov"] = _para_numero(df["mov"], separador)
    df["cod_conta"] = df["cod_conta"].astype(str).str.strip()
    return df


def listar_arquivos_por_ano(pastas: str | Path | list[str | Path]) -> dict[int, list[Path]]:
    """
    Junta os arquivos de uma ou mais pastas: {ano: [caminhos]}.

    Cada pasta tem no máximo um arquivo por ano (listar_arquivos). Um ano que falte numa das
    pastas aparece só com os arquivos das demais, e a conferência acusa as universidades faltando.
    """
    if isinstance(pastas, (str, Path)):
        pastas = [pastas]
    por_ano: dict[int, list[Path]] = {}
    for pasta in pastas:
        for ano, caminho in listar_arquivos(pasta).items():
            por_ano.setdefault(ano, []).append(caminho)
    return dict(sorted(por_ano.items()))


def ler_ano_arquivos(caminhos: list[str | Path], com_nomes: bool = False) -> pd.DataFrame:
    """Lê os arquivos de um mesmo ano (um por pasta) e devolve uma tabela única."""
    return pd.concat([ler_ano(c, com_nomes=com_nomes) for c in caminhos], ignore_index=True)
