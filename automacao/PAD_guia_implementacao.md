# Guia de Implementação — Power Automate Desktop
# Robô: Download de Documentos do Conselho Municipal (ICMS Esportivo)

---

## Pré-requisitos

- [ ] Power Automate Desktop instalado
- [ ] Microsoft Edge instalado
- [ ] Criar pasta base: `C:\ICMS_Downloads\2025_Conselho\`
- [ ] Ter em mãos: usuário e senha admin do sistema

---

## Como usar este guia

No PAD, cada linha abaixo com `▶ AÇÃO:` corresponde a uma ação que você adiciona no painel de fluxo.
As linhas com `📝 Configuração:` indicam os parâmetros que você preenche na ação.

---

## BLOCO 1 — Variáveis de Configuração

> Adicione estas variáveis no início do fluxo antes de qualquer ação.

```
▶ AÇÃO: Definir variável
📝 Nome: UsuarioSistema
📝 Valor: SEU_USUARIO_AQUI

▶ AÇÃO: Definir variável
📝 Nome: SenhaSistema
📝 Valor: SUA_SENHA_AQUI  ← use "Variável de entrada sensível" para não expor a senha

▶ AÇÃO: Definir variável
📝 Nome: PastaBase
📝 Valor: C:Projetos\analise-icms\ICMS_Downloads\2025_Conselho

▶ AÇÃO: Definir variável
📝 Nome: UrlSistema
📝 Valor: http://www.icms.esportes.mg.gov.br

▶ AÇÃO: Definir variável
📝 Nome: ContadorErros
📝 Valor: 0
```

---

## BLOCO 2 — Login no Sistema

```
▶ AÇÃO: Abrir um novo Microsoft Edge
📝 URL inicial: %UrlSistema%
📝 Janela: Normal
📝 Variável gerada: Browser

▶ AÇÃO: Aguardar elemento de página web
📝 Navegador: Browser
📝 Elemento: campo de usuário (inspecionar no site para pegar seletor)
📝 Timeout: 30 segundos

▶ AÇÃO: Preencher campo de texto na página web
📝 Navegador: Browser
📝 Elemento: campo usuário
📝 Texto: %UsuarioSistema%
📝 Modo: Substituir

▶ AÇÃO: Preencher campo de texto na página web
📝 Navegador: Browser
📝 Elemento: campo senha
📝 Texto: %SenhaSistema%
📝 Modo: Substituir

▶ AÇÃO: Clicar em link na página web
📝 Navegador: Browser
📝 Elemento: botão "Entrar" / "Login"

▶ AÇÃO: Aguardar elemento de página web
📝 Elemento: menu principal (confirma que login funcionou)
📝 Timeout: 30 segundos
```

---

## BLOCO 3 — Extrair Lista de Municípios

```
▶ AÇÃO: Ir para a página web
📝 Navegador: Browser
📝 URL: %UrlSistema%/listar-municipios   ← ajustar conforme URL real

▶ AÇÃO: Clicar em link na página web
📝 Elemento: link "Com Solicitação"

▶ AÇÃO: Aguardar elemento de página web
📝 Elemento: tabela de municípios
📝 Timeout: 30 segundos

▶ AÇÃO: Extrair dados de página web
📝 Navegador: Browser
📝 O que extrair: tabela completa de municípios
   → Coluna 1: Código do município
   → Coluna 2: Nome do município
   → Coluna 3: Link de acesso (href do botão/link do município)
📝 Variável gerada: ListaMunicipios (DataTable)

▶ AÇÃO: Obter número de linhas em DataTable
📝 DataTable: ListaMunicipios
📝 Variável gerada: TotalMunicipios
```

---

## BLOCO 4 — Loop Principal por Município

```
▶ AÇÃO: Para cada linha em DataTable
📝 DataTable: ListaMunicipios
📝 Variável de linha: MunicipioAtual

  ── DENTRO DO LOOP ──────────────────────────────────────

  ▶ AÇÃO: Definir variável
  📝 Nome: CodigoMunicipio
  📝 Valor: %MunicipioAtual['codigo']%

  ▶ AÇÃO: Definir variável
  📝 Nome: NomeMunicipio
  📝 Valor: %MunicipioAtual['nome']%

  ▶ AÇÃO: Definir variável
  📝 Nome: CaminhoPasta
  📝 Valor: %PastaBase%\%CodigoMunicipio%_%NomeMunicipio%

  ── VERIFICAR SE JÁ FOI BAIXADO (retomada automática) ───

  ▶ AÇÃO: Se pasta existe
  📝 Pasta: %CaminhoPasta%
  📝 SE existir → AÇÃO: Próxima iteração (pular este município)

  ── CRIAR ESTRUTURA DE PASTAS ────────────────────────────

  ▶ AÇÃO: Criar pasta
  📝 Caminho: %CaminhoPasta%\01_Leis_Decretos

  ▶ AÇÃO: Criar pasta
  📝 Caminho: %CaminhoPasta%\02_Regimentos

  ▶ AÇÃO: Criar pasta
  📝 Caminho: %CaminhoPasta%\03_Nomeacoes

  ▶ AÇÃO: Criar pasta
  📝 Caminho: %CaminhoPasta%\04_Atas_Reuniao
```

---

## BLOCO 5 — Emular Município

```
  (ainda dentro do loop do município)

  ▶ AÇÃO: Clicar em link na página web
  📝 Elemento: link com nome do município na tabela

  ▶ AÇÃO: Aguardar elemento de página web
  📝 Elemento: botão "Emular"
  📝 Timeout: 20 segundos

  ▶ AÇÃO: Clicar em link na página web
  📝 Elemento: botão "Emular"

  ▶ AÇÃO: Aguardar elemento de página web
  📝 Elemento: menu "Meu Município"
  📝 Timeout: 20 segundos

  ▶ AÇÃO: Clicar em link na página web
  📝 Elemento: "Meu Município" no menu

  ▶ AÇÃO: Clicar em link na página web
  📝 Elemento: "Documentos"

  ▶ AÇÃO: Aguardar elemento de página web
  📝 Elemento: tela de documentos / abas de categorias
  📝 Timeout: 30 segundos
```

---

## BLOCO 6 — Download por Categoria

> Repita este padrão para cada uma das 4 categorias.
> Substitua `[NOME_ABA]` e `[PASTA_DESTINO]` conforme a categoria.

```
  ── CATEGORIA: Leis / Decretos de Criação ──────────────

  ▶ AÇÃO: Definir variável
  📝 Nome: ContadorLeis
  📝 Valor: 0

  ▶ AÇÃO: Clicar em link na página web
  📝 Elemento: aba "Leis / Decretos de Criação"

  ▶ AÇÃO: Aguardar elemento de página web
  📝 Elemento: tabela de documentos (ou mensagem "sem documentos")
  📝 Timeout: 15 segundos

  ▶ AÇÃO: Extrair dados de página web
  📝 Extrair: atributo href de todos os ícones de documento na coluna "Arquivo"
  📝 Variável gerada: ListaUrlsLeis (List)

  ▶ AÇÃO: Para cada item em List
  📝 List: ListaUrlsLeis
  📝 Variável: UrlDocumento

    ▶ AÇÃO: Extrair nome do arquivo da URL
    📝 Usar: Obter subcadeia de texto
    📝 Texto: %UrlDocumento%
    📝 Lógica: pegar o trecho após o último "/"
    📝 Variável: NomeArquivo

    ▶ AÇÃO: Baixar arquivo da web
    📝 URL: %UrlDocumento%
    📝 Destino: %CaminhoPasta%\01_Leis_Decretos\%NomeArquivo%
    📝 Sobrescrever se existir: Não

    ▶ AÇÃO: Incrementar variável
    📝 Variável: ContadorLeis

    ▶ AÇÃO: Aguardar
    📝 Duração: 1 segundo  ← respeitar o servidor

  ── REPETIR PARA AS OUTRAS 3 CATEGORIAS ─────────────────
  (mesma estrutura, mudando aba, pasta destino e variável contador)

  Categoria 2: Regimentos Internos     → 02_Regimentos   → ContadorRegimentos
  Categoria 3: Nomeações               → 03_Nomeacoes    → ContadorNomeacoes
  Categoria 4: Atas de Reunião         → 04_Atas_Reuniao → ContadorAtas
```

---

## BLOCO 7 — Sair da Emulação

```
  ▶ AÇÃO: Clicar em link na página web
  📝 Elemento: link "Sair da emulação" ou "Voltar ao perfil de administrador"

  ▶ AÇÃO: Aguardar elemento de página web
  📝 Elemento: tabela de municípios (confirma retorno ao admin)
  📝 Timeout: 20 segundos
```

---

## BLOCO 8 — Registrar Log no Excel

```
  ▶ AÇÃO: Gravar na planilha do Excel
  📝 Arquivo: %PastaBase%\_LOG_downloads.xlsx
  📝 Planilha: Log
  📝 Linha: próxima linha vazia
  📝 Dados:
    - Coluna A: %CodigoMunicipio%
    - Coluna B: %NomeMunicipio%
    - Coluna C: %ContadorLeis%
    - Coluna D: %ContadorRegimentos%
    - Coluna E: %ContadorNomeacoes%
    - Coluna F: %ContadorAtas%
    - Coluna G: = C + D + E + F (total)
    - Coluna H: OK
    - Coluna I: %DataHoraAtual%   (usar ação "Obter data e hora atual")

  ── FIM DO LOOP PRINCIPAL ────────────────────────────────
```

---

## BLOCO 9 — Tratamento de Erros (envolver blocos críticos)

```
▶ AÇÃO: Bloco "Em caso de erro"
   (envolver os Blocos 5, 6 e 7 dentro de um bloco de tratamento)

   Ao ocorrer erro:
   ▶ AÇÃO: Registrar mensagem de erro no Excel
   📝 Coluna H: ❌ ERRO: %LastError%

   ▶ AÇÃO: Tentar navegar de volta à lista de municípios
   📝 URL: %UrlSistema%/listar-municipios

   ▶ AÇÃO: Verificar se sessão expirou
   📝 Se a URL atual contém "login" → executar o Bloco 2 novamente

   ▶ AÇÃO: Incrementar ContadorErros

   ▶ AÇÃO: Próxima iteração (continuar com próximo município)
```

---

## BLOCO 10 — Mensagem Final

```
▶ AÇÃO: Exibir mensagem
📝 Texto: Download concluído!
   Municípios processados: %TotalMunicipios%
   Erros encontrados: %ContadorErros%
   Arquivos salvos em: %PastaBase%
```

---

## Dicas Importantes

### Como inspecionar elementos no Edge (para pegar os seletores)
1. Abra o sistema no Edge
2. Clique com botão direito no elemento (campo, botão, link)
3. Selecione "Inspecionar"
4. No painel do DevTools: clique com botão direito na linha HTML destacada
5. Copie → "Copiar seletor CSS" ou "Copiar XPath"
6. Use esse seletor no PAD na aba "Seletor personalizado"

### Sobre a extração de URLs dos ícones de documento
- O ícone de documento provavelmente é uma tag `<a href="...pdf">` ou `<img>` dentro de um `<a>`
- No PAD, use "Extrair dados de página web" → modo "Específico"
- Selecione o primeiro ícone → o PAD pergunta o que extrair → escolha o atributo `href`
- O PAD detecta o padrão e extrai todos automaticamente

### Sobre senhas
- Nunca salve a senha em texto puro no fluxo
- Use: Variável de Entrada → marcar como "Sensível" → o PAD encripta

### Sobre paginação
- Se a lista de municípios tiver paginação (ex.: 50 por página), será necessário
  adicionar lógica para clicar em "Próxima página" até não haver mais páginas
- Verificar isso no sistema antes de construir

---

## Ordem de Construção Sugerida (para testar antes de rodar os 700)

1. Construir e testar apenas o **Login** (Bloco 2)
2. Adicionar **Extração da lista** (Bloco 3) — verificar se captura corretamente
3. Adicionar o **Loop** com apenas 1 município hardcoded (Bloco 4)
4. Adicionar **Emulação** (Bloco 5) e verificar navegação
5. Adicionar **Download de 1 categoria** (Bloco 6 parcial) e verificar arquivos
6. Completar as **4 categorias** e o **Log** (Blocos 6–8)
7. Adicionar **tratamento de erros** (Bloco 9)
8. Rodar para **5 municípios** → validar estrutura e log
9. Rodar para **50 municípios** → validar estabilidade
10. Executar para os **700 municípios** (preferencialmente fora do horário comercial)
