$ErrorActionPreference = 'Stop'
$env:GIT_TERMINAL_PROMPT = '0'
$credentialReply = "protocol=https`nhost=github.com`n`n" | git -c credential.interactive=false credential fill
if ($LASTEXITCODE -ne 0) { throw 'Credencial de GitHub no disponible.' }
$credentialFields = @{}
foreach ($entry in $credentialReply) { $pair = $entry -split '=', 2; if ($pair.Length -eq 2) { $credentialFields[$pair[0]]=$pair[1] } }
$env:GH_TOKEN = $credentialFields['password']
function Assert-Gh { if ($LASTEXITCODE -ne 0) { throw 'Falló una operación de GitHub.' } }
