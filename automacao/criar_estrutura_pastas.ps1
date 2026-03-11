# Script PowerShell: Criar estrutura de pastas e arquivo de log para o robô PAD
# Execute este script UMA VEZ antes de rodar o fluxo PAD

$PastaBase = "C:\ICMS_Downloads\2025_Conselho"

# Criar pasta base
New-Item -ItemType Directory -Force -Path $PastaBase | Out-Null

# Criar arquivo de log Excel (CSV que pode ser aberto no Excel)
$LogPath = "$PastaBase\_LOG_downloads.csv"

if (-not (Test-Path $LogPath)) {
    $Header = "Codigo,Nome_Municipio,Qtd_Leis_Decretos,Qtd_Regimentos,Qtd_Nomeacoes,Qtd_Atas,Total_Docs,Status,Data_Hora"
    $Header | Out-File -FilePath $LogPath -Encoding UTF8
    Write-Host "Arquivo de log criado: $LogPath"
}

Write-Host "Estrutura criada com sucesso em: $PastaBase"
Write-Host "Pronto para rodar o fluxo PAD!"
