"""
Estrutura a lista de municípios para o robô de download:

  1. Lê TableListaCME.ods   → coluna A (sem rótulo) = nomes dos municípios
  2. Lê id_municipio.ods    → colunas: id | nome | codigo_ibge
  3. Cruza pelo nome do município para recuperar id e codigo_ibge
  4. Monta planilha final com colunas de controle para o robô

Dependências:
    pip install pandas odfpy unidecode
"""

import pandas as pd
from pathlib import Path
from unidecode import unidecode  # normaliza acentos para comparação

# ─── CAMINHOS ─────────────────────────────────────────────────────────────────

PASTA            = Path(r"C:\Users\thais\Projetos\analise-icms\ICMS_Downloads")
ARQUIVO_LISTA    = PASTA / "TableListaCME.ods"
ARQUIVO_IDS      = PASTA / "id_municipio.ods"
ARQUIVO_SAIDA    = PASTA / "lista_conselhos.ods"

# ─── COLUNAS DO id_municipio.xlsx ─────────────────────────────────────────────
# Ajuste se os nomes das colunas forem diferentes

COL_ID          = "id"           # coluna com o ID interno
COL_NOME_IDS    = "nome"         # coluna usada para cruzar com o nome do município
COL_IBGE        = "codigo_ibge"  # coluna com o código IBGE

# ─── FUNÇÕES AUXILIARES ───────────────────────────────────────────────────────

def normalizar(texto: str) -> str:
    """Remove acentos e padroniza maiúsculas para comparação."""
    if pd.isna(texto):
        return ""
    return unidecode(str(texto)).upper().strip()

# ─── 1. LER TABELA DE MUNICÍPIOS (coluna A sem rótulo) ───────────────────────

print("Lendo TableListaCME.ods...")
df_lista = pd.read_excel(ARQUIVO_LISTA, header=None, usecols=[0], dtype=str, engine="odf")
df_lista.columns = ["nome_municipio"]
df_lista["nome_municipio"] = df_lista["nome_municipio"].str.strip()

# Remover linhas vazias ou que sejam cabeçalho acidental
df_lista = df_lista.dropna(subset=["nome_municipio"])
df_lista = df_lista[df_lista["nome_municipio"].str.strip() != ""]

print(f"  {len(df_lista)} municípios encontrados.")

# ─── 2. LER TABELA DE IDs ─────────────────────────────────────────────────────

print("\nLendo id_municipio.ods...")
df_ids = pd.read_excel(ARQUIVO_IDS, dtype=str, engine="odf")
print(f"  {len(df_ids)} registros | Colunas: {list(df_ids.columns)}")

df_ids[COL_ID]       = df_ids[COL_ID].str.strip()
df_ids[COL_NOME_IDS] = df_ids[COL_NOME_IDS].str.strip()
df_ids[COL_IBGE]     = df_ids[COL_IBGE].str.strip()

# ─── 3. CRUZAR PELO NOME (com normalização para evitar erros de acento) ───────

print("\nCruzando pelo nome do município...")

df_lista["_chave"]  = df_lista["nome_municipio"].apply(normalizar)
df_ids["_chave"]    = df_ids[COL_NOME_IDS].apply(normalizar)

df_merged = df_lista.merge(
    df_ids[["_chave", COL_ID, COL_IBGE]],
    on="_chave",
    how="left"
)

df_merged.rename(columns={
    COL_ID:   "id_municipio",
    COL_IBGE: "codigo_ibge",
}, inplace=True)

df_merged.drop(columns=["_chave"], inplace=True)

# ─── 4. MONTAR ESTRUTURA FINAL ────────────────────────────────────────────────

df_final = df_merged[[
    "id_municipio",
    "codigo_ibge",
    "nome_municipio",
]].copy()

# Colunas de contagem (preenchidas pelo robô PAD durante o download)
df_final["qtd_leis_decretos"] = ""
df_final["qtd_regimentos"]    = ""
df_final["qtd_nomeacoes"]     = ""
df_final["qtd_atas"]          = ""
df_final["total_docs"]        = ""

# Coluna de status do download
df_final["status"] = "PENDENTE"  # PENDENTE | OK | ERRO | PULADO

# ─── 5. REMOVER LINHAS SEM ID ─────────────────────────────────────────────────

sem_id = df_final[df_final["id_municipio"].isna() | (df_final["id_municipio"] == "")]

if len(sem_id) > 0:
    print(f"\n   ⚠️  {len(sem_id)} municípios SEM id_municipio — serão removidos:")
    for nome in sem_id["nome_municipio"].values:
        print(f"      · {nome}")

    # Salvar lista dos removidos para revisão manual
    arquivo_pendentes = PASTA / "municipios_sem_id.ods"
    sem_id[["nome_municipio"]].to_excel(arquivo_pendentes, index=False, engine="odf")
    print(f"\n   Lista salva para revisão: {arquivo_pendentes}")
    print("   Verifique se os nomes diferem entre as duas planilhas.")

    df_final = df_final[df_final["id_municipio"].notna() & (df_final["id_municipio"] != "")]
    print(f"\n   Municípios mantidos após remoção: {len(df_final)}")
else:
    print("   ✅ Todos os municípios tiveram ID encontrado.")

# ─── 6. SALVAR ────────────────────────────────────────────────────────────────

ARQUIVO_SAIDA.parent.mkdir(parents=True, exist_ok=True)
df_final.to_excel(ARQUIVO_SAIDA, index=False, sheet_name="Municípios", engine="odf")

print(f"\n✅ Arquivo salvo: {ARQUIVO_SAIDA}")
print(f"   Total de municípios: {len(df_final)}")

print(f"\n✅ Total final salvo: {len(df_final)} municípios")
