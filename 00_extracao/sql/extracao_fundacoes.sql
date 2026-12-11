-- =============================================================================
-- EXTRAÇÃO DAS FUNDAÇÕES: movimento líquido mensal, 24 universidades fundações
-- -----------------------------------------------------------------------------
-- Mesma consulta de extracao_mestrado_v2.sql (usada nas 45 universidades
-- autarquias), com uma única mudança: a lista de órgãos passa a ter as 24
-- universidades constituídas como fundação, incluídas no universo pela D51.
-- Os códigos vêm do diagnóstico 4 (diagnostico_4a.csv, 19/11/2026), em que
-- as 24 têm dados de 2016 a 2025.
--
-- O filtro é pelo órgão, e não pela UG: todas as UGs de cada universidade
-- saem no resultado (colunas CO_UG e NO_UG), inclusive as que surgem ou
-- deixam de existir ao longo dos anos (por exemplo, a UFMT passou de 3 para
-- 2 UGs em 2021).
--
-- Os arquivos das 45, já conferidos, não mudam. Os das 24 ficam numa pasta
-- própria, porque o código lê um arquivo por ano em cada pasta.
--
-- COMO USAR: troque o ano na linha marcada com <<< ANO e rode uma vez para
-- cada ano de 2016 a 2025 (10 execuções), com o limite de linhas do SQuirrel
-- desligado. Exporte cada resultado como exportacao_universidades_fundacoes_AAAA.csv, com
-- as mesmas opções de exportação usadas nos arquivos das 45 (o código aceita
-- vírgula ou ponto e vírgula como separador). Comece por 2016 e envie o
-- arquivo para conferência antes de rodar os demais. Destino no repositório:
-- 00_extracao/dados_brutos_fundacoes/exportacao_universidades_fundacoes_AAAA.zip.
--
-- Se o SQuirrel acusar que alguma tabela não existe, acrescente o prefixo
-- MS_33393_DWTG_PRO. ao nome das tabelas (ex.: MS_33393_DWTG_PRO.WD_MES).
--
-- Códigos das 24 universidades fundações:
--   26230 UNIVASF   26250 UFRR     26251 UFT      26266 UNIPAMPA
--   26268 UNIR      26270 UFAM     26271 UnB      26272 UFMA
--   26273 FURG      26274 UFU      26275 UFAC     26276 UFMT
--   26277 UFOP      26278 UFPel    26279 UFPI     26280 UFSCar
--   26281 UFS       26282 UFV      26283 UFMS     26284 UFCSPA
--   26285 UFSJ      26286 UNIFAP   26350 UFGD     26352 UFABC
-- =============================================================================

select	pa11.ID_ANO_LANC  ID_ANO_LANC,
	pa11.ID_MES_LANC  ID_MES_LANC,
	max(a16.SG_MES_COMPLETO)  SG_MES_COMPLETO,
	pa11.ID_ORGAO_SUPE  ID_ORGAO_SUPE,
	max(a19.CO_ORGAO_SUPE)  CO_ORGAO_SUPE,
	max(a19.NO_ORGAO_SUPE)  NO_ORGAO_SUPE,
	pa11.ID_ORGAO  ID_ORGAO,
	max(a18.CO_ORGAO)  CO_ORGAO,
	max(a18.NO_ORGAO)  NO_ORGAO,
	pa11.ID_UG_EXEC  ID_UG_EXEC,
	max(a17.CO_UG)  CO_UG,
	max(a17.NO_UG)  NO_UG,
	pa11.ID_CONTA_CONTABIL  ID_CONTA_CONTABIL,
	max(a13.NO_CONTA_CONTABIL)  NO_CONTA_CONTABIL,
	pa11.ID_GRUPO_DESPESA_NADE  ID_GRUPO_DESPESA_NADE,
	max(a15.NO_GRUPO_DESPESA_NADE)  NO_GRUPO_DESPESA_NADE,
	pa11.ID_ELEMENTO_DESPESA_NADE  ID_ELEMENTO_DESPESA_NADE,
	max(a14.CO_ELEMENTO_DESPESA_NADE)  CO_NATUREZA_DESPESA,
	max(a14.NO_ELEMENTO_DESPESA_NADE)  NO_NATUREZA_DESPESA,
	max(pa11.MOVIMLQUIDONOMSRCONTACONTBIL)  MOVIMLQUIDONOMSRCONTACONTBIL
from	(select	a16.ID_ORGAO_SUPE  ID_ORGAO_SUPE,
		a15.ID_ORGAO_UG  ID_ORGAO,
		a15.ID_UG  ID_UG_EXEC,
		a11.ID_ANO_LANC  ID_ANO_LANC,
		a11.ID_MES_LANC  ID_MES_LANC,
		a11.ID_GRUPO_DESPESA_NADE  ID_GRUPO_DESPESA_NADE,
		a11.ID_ELEMENTO_DESPESA_NADE  ID_ELEMENTO_DESPESA_NADE,
		a14.ID_CONTA_CONTABIL_DESTINO  ID_CONTA_CONTABIL,
		sum((a11.VA_MOVIMENTO_LIQUIDO * a13.PE_TAXA))  MOVIMLQUIDONOMSRCONTACONTBIL
	from	WF_LANCAMENTO_EP04	a11
		join	WD_MOEDA	a12
		  on 	(a11.ID_MOEDA_UG_EXEC_H = a12.ID_MOEDA)
		join	WD_TAXA_CAMBIO_MENSAL	a13
		  on 	(a12.ID_MOEDA = a13.ID_MOEDA_ORIGEM)
		join	WD_CONTA_CONTABIL_EXERCICIO	a14
		  on 	(a11.ID_ANO_LANC = a14.ID_ANO and
		a11.ID_CONTA_CONTABIL_LANC = a14.ID_CONTA_CONTABIL)
		join	WD_UG_EXERCICIO	a15
		  on 	(a11.ID_ANO_LANC = a15.ID_ANO and
		a11.ID_UG_EXEC = a15.ID_UG)
		join	WD_ORGAO_EXERCICIO	a16
		  on 	(a15.ID_ANO = a16.ID_ANO and
		a15.ID_ORGAO_UG = a16.ID_ORGAO)
		join	WD_CONTA_CONTABIL	a17
		  on 	(a14.ID_CONTA_CONTABIL_DESTINO = a17.ID_CONTA_CONTABIL)
	where	(a11.ID_ANO_LANC in (2016)   -- <<< ANO
	 and a17.ID_CLASSE_CCON in (1, 2, 3, 4, 6, 8)
	 and a15.ID_ORGAO_UG in (26230, 26250, 26251, 26266, 26268, 26270, 26271, 26272, 26273, 26274, 26275, 26276, 26277, 26278, 26279, 26280, 26281, 26282, 26283, 26284, 26285, 26286, 26350, 26352)
	 and a13.ID_ANO = a11.ID_ANO_LANC
	 and a13.ID_MES = a11.ID_MES_LANC)
	group by	a16.ID_ORGAO_SUPE,
		a15.ID_ORGAO_UG,
		a15.ID_UG,
		a11.ID_ANO_LANC,
		a11.ID_MES_LANC,
		a11.ID_GRUPO_DESPESA_NADE,
		a11.ID_ELEMENTO_DESPESA_NADE,
		a14.ID_CONTA_CONTABIL_DESTINO
	)	pa11
	join	WD_CONTA_CONTABIL	a13
	  on 	(pa11.ID_CONTA_CONTABIL = a13.ID_CONTA_CONTABIL)
	join	WD_ELEMENTO_DESPESA_NADE	a14
	  on 	(pa11.ID_ELEMENTO_DESPESA_NADE = a14.ID_ELEMENTO_DESPESA_NADE)
	join	WD_GRUPO_DESPESA_NADE	a15
	  on 	(pa11.ID_GRUPO_DESPESA_NADE = a15.ID_GRUPO_DESPESA_NADE)
	join	WD_MES	a16
	  on 	(pa11.ID_ANO_LANC = a16.ID_ANO and
	pa11.ID_MES_LANC = a16.ID_MES)
	join	WD_UG	a17
	  on 	(pa11.ID_UG_EXEC = a17.ID_UG)
	join	WD_ORGAO	a18
	  on 	(pa11.ID_ORGAO = a18.ID_ORGAO)
	join	WD_ORGAO_SUPE	a19
	  on 	(pa11.ID_ORGAO_SUPE = a19.ID_ORGAO_SUPE)
group by	pa11.ID_ANO_LANC,
	pa11.ID_MES_LANC,
	pa11.ID_ORGAO_SUPE,
	pa11.ID_ORGAO,
	pa11.ID_UG_EXEC,
	pa11.ID_CONTA_CONTABIL,
	pa11.ID_GRUPO_DESPESA_NADE,
	pa11.ID_ELEMENTO_DESPESA_NADE
