"""
Extrai a lista de municípios do sistema ICMS Esportivo
e salva em C:\ICMS_Downloads\lista_conselhos.ods

Dependências:
    pip install requests beautifulsoup4 odfpy
"""

import requests
from bs4 import BeautifulSoup
import odf.opendocument
import odf.table
import odf.text
from pathlib import Path
import getpass
from datetime import datetime

# ─── CONFIGURAÇÃO ────────────────────────────────────────────────────────────

URL_BASE   = "http://www.icms.esportes.mg.gov.br"
SAIDA_ODS  = Path(r"C:\ICMS_Downloads\lista_conselhos.ods")

# ─── LOGIN ────────────────────────────────────────────────────────────────────

def fazer_login(session: requests.Session, usuario: str, senha: str) -> bool:
    """Faz login no sistema e retorna True se bem-sucedido."""

    # Primeiro acesso para pegar cookies de sessão e token CSRF (se houver)
    resp = session.get(URL_BASE, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # Tentar encontrar token CSRF (comum em sistemas PHP/Laravel)
    csrf_token = None
    token_field = soup.find("input", {"name": "_token"}) or \
                  soup.find("input", {"name": "csrf_token"}) or \
                  soup.find("input", {"name": "__RequestVerificationToken"})
    if token_field:
        csrf_token = token_field.get("value")

    # Tentar encontrar a URL de login e o action do form
    form_login = soup.find("form")
    action_url = URL_BASE
    if form_login and form_login.get("action"):
        action_raw = form_login["action"]
        action_url = action_raw if action_raw.startswith("http") else URL_BASE + action_raw

    # Montar payload — ajuste os nomes dos campos conforme o HTML real do sistema
    payload = {
        "usuario": usuario,   # pode ser "login", "email", "username" — ajustar
        "senha":   senha,     # pode ser "password", "pass" — ajustar
    }
    if csrf_token:
        payload["_token"] = csrf_token

    resp_login = session.post(action_url, data=payload, timeout=30)
    resp_login.raise_for_status()

    # Verificar se login funcionou (ajustar conforme resposta real do sistema)
    if "Sair" in resp_login.text or "logout" in resp_login.text.lower():
        print("✅ Login realizado com sucesso.")
        return True
    else:
        print("❌ Falha no login. Verifique usuário/senha ou os nomes dos campos.")
        print("   Salvo debug em: debug_login.html")
        Path("debug_login.html").write_text(resp_login.text, encoding="utf-8")
        return False


# ─── EXTRAÇÃO DA LISTA ────────────────────────────────────────────────────────

def obter_lista_municipios(session: requests.Session) -> list[dict]:
    """Navega até a lista de municípios com solicitação e extrai os dados."""

    # URL confirmada pela barra de endereço do Edge
    url_lista = f"{URL_BASE}/pesquisar_conselhos_administracao"

    resp = session.get(url_lista, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # Clicar em "Com Solicitação" pode ser um link — tentar encontrar
    link_com_sol = soup.find("a", string=lambda t: t and "Com Solicitação" in t)
    if link_com_sol:
        href = link_com_sol.get("href", "")
        url_com_sol = href if href.startswith("http") else URL_BASE + href
        resp = session.get(url_com_sol, timeout=30)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

    # Extrair tabela de municípios
    municipios = []
    tabela = soup.find("table")

    if not tabela:
        print("⚠️  Tabela não encontrada. Salvo debug em: debug_lista.html")
        Path("debug_lista.html").write_text(resp.text, encoding="utf-8")
        return []

    # Capturar cabeçalhos
    cabecalhos = []
    header_row = tabela.find("tr")
    if header_row:
        cabecalhos = [th.get_text(strip=True) for th in header_row.find_all(["th", "td"])]

    # Capturar linhas de dados
    linhas = tabela.find_all("tr")[1:]  # pular o cabeçalho
    for linha in linhas:
        celulas = linha.find_all("td")
        if not celulas:
            continue

        dados = {cabecalhos[i] if i < len(cabecalhos) else f"col_{i}": cel.get_text(strip=True)
                 for i, cel in enumerate(celulas)}

        # Tentar capturar o link/id do município
        link = linha.find("a")
        if link:
            dados["_link"] = link.get("href", "")

        municipios.append(dados)

    print(f"✅ {len(municipios)} municípios encontrados.")
    return municipios


# ─── SALVAR EM ODS ────────────────────────────────────────────────────────────

def salvar_ods(municipios: list[dict], caminho: Path):
    """Salva a lista de municípios em formato .ods"""

    if not municipios:
        print("⚠️  Nenhum dado para salvar.")
        return

    doc = odf.opendocument.OpenDocumentSpreadsheet()
    planilha = odf.table.Table(name="Municípios")

    cabecalhos = list(municipios[0].keys())

    # Linha de cabeçalho
    linha_cab = odf.table.TableRow()
    for col in cabecalhos:
        celula = odf.table.TableCell()
        celula.addElement(odf.text.P(text=str(col)))
        linha_cab.addElement(celula)
    planilha.addElement(linha_cab)

    # Linhas de dados
    for mun in municipios:
        linha = odf.table.TableRow()
        for col in cabecalhos:
            celula = odf.table.TableCell()
            celula.addElement(odf.text.P(text=str(mun.get(col, ""))))
            linha.addElement(celula)
        planilha.addElement(linha)

    # Aba de metadados
    aba_meta = odf.table.Table(name="Info")
    for texto in [
        f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
        f"Total de municípios: {len(municipios)}",
        "Fonte: icms.esportes.mg.gov.br",
    ]:
        r = odf.table.TableRow()
        c = odf.table.TableCell()
        c.addElement(odf.text.P(text=texto))
        r.addElement(c)
        aba_meta.addElement(r)

    doc.spreadsheet.addElement(planilha)
    doc.spreadsheet.addElement(aba_meta)

    caminho.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(caminho))
    print(f"✅ Arquivo salvo: {caminho}")
    print(f"   Total de linhas: {len(municipios)}")


# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    print("=== Extrator de Municípios — ICMS Esportivo ===\n")

    usuario = input("Usuário: ").strip()
    senha   = getpass.getpass("Senha: ")

    session = requests.Session()
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/120.0.0.0 Safari/537.36"
    })

    if not fazer_login(session, usuario, senha):
        print("\n⚠️  Verifique os nomes dos campos do formulário no arquivo debug_login.html")
        print("   e ajuste o dicionário 'payload' no script.")
        return

    municipios = obter_lista_municipios(session)

    if municipios:
        salvar_ods(municipios, SAIDA_ODS)
    else:
        print("\n⚠️  Se a tabela não foi encontrada, abra debug_lista.html no navegador")
        print("   para ver o HTML real e ajustar os seletores no script.")


if __name__ == "__main__":
    main()
