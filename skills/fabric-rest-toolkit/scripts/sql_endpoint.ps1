# Roda um arquivo .sql no SQL analytics endpoint de um lakehouse (somente leitura, T-SQL).
# uso: powershell -File sql_endpoint.ps1 -File consulta.sql [-Server x.datawarehouse.fabric.microsoft.com] [-Database lk_gold]
# Server/Database/tenant vem de config/ambiente.local.json quando nao informados.
param([Parameter(Mandatory = $true)][string]$File, [string]$Server, [string]$Database)
$ErrorActionPreference = "Stop"
$raiz = Resolve-Path (Join-Path $PSScriptRoot "..\..\..")
$cfgPath = Join-Path $raiz "config\ambiente.local.json"
$cfg = if (Test-Path $cfgPath) { Get-Content $cfgPath -Raw -Encoding UTF8 | ConvertFrom-Json } else { $null }
$tenant = if ($env:FABRIC_TENANT_ID) { $env:FABRIC_TENANT_ID } else { $cfg.tenant_id }
$az = if ($env:AZ_CLI) { $env:AZ_CLI } elseif ($cfg.az_cli) { $cfg.az_cli } else { "az" }
if (-not $Server) { $Server = $cfg.sql_endpoint.server }
if (-not $Database) { $Database = $cfg.sql_endpoint.database }
$t = & $az account get-access-token --tenant $tenant --resource "https://database.windows.net/" --query accessToken -o tsv
$c = New-Object System.Data.SqlClient.SqlConnection("Server=$Server;Database=$Database;Encrypt=True;Connect Timeout=60")
$c.AccessToken = $t; $c.Open()
$cmd = $c.CreateCommand(); $cmd.CommandTimeout = 600
$cmd.CommandText = [IO.File]::ReadAllText((Resolve-Path $File), [Text.Encoding]::UTF8)
$r = $cmd.ExecuteReader()
do { $dt = New-Object System.Data.DataTable; $dt.Load($r); $dt | Format-Table -AutoSize | Out-String -Width 300 } while (-not $r.IsClosed)
$c.Close()
