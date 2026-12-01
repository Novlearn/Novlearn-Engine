[CmdletBinding(DefaultParameterSetName = 'Copy')]
param(
    [Parameter(Mandatory, ParameterSetName = 'Prepare')]
    [switch]$Prepare,

    [Parameter(Mandatory, ParameterSetName = 'Copy')]
    [ValidatePattern('^[0-9]+$')]
    [string]$RunId,

    [string]$OpenSslPath
)

$ErrorActionPreference = 'Stop'
$repository = 'Novlearn/Novlearn-Engine'
$workflow = 'Promote or roll back Engine production'

if (-not $OpenSslPath) {
    $opensslCommand = Get-Command openssl.exe -ErrorAction SilentlyContinue
    if ($opensslCommand) {
        $OpenSslPath = $opensslCommand.Source
    } else {
        $OpenSslPath = Join-Path $env:ProgramFiles 'Git/usr/bin/openssl.exe'
    }
}
if (-not (Test-Path -LiteralPath $OpenSslPath -PathType Leaf)) {
    throw 'OpenSSL is required. Install Git for Windows or use -OpenSslPath.'
}

$keyDirectory = Join-Path $env:LOCALAPPDATA 'Novlearn/EngineProductionHandoff'
$privateKey = Join-Path $keyDirectory 'recipient-private.pem'

if ($Prepare) {
    New-Item -ItemType Directory -Path $keyDirectory -Force | Out-Null
    if (-not (Test-Path -LiteralPath $privateKey -PathType Leaf)) {
        $temporaryKey = Join-Path $keyDirectory ([Guid]::NewGuid().ToString('N') + '.pem')
        try {
            & $OpenSslPath genpkey -quiet -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out $temporaryKey 2>$null
            if ($LASTEXITCODE -ne 0) { throw 'Could not generate the local RSA key.' }
            Move-Item -LiteralPath $temporaryKey -Destination $privateKey
        } finally {
            if (Test-Path -LiteralPath $temporaryKey) {
                Remove-Item -LiteralPath $temporaryKey -Force
            }
        }
    }
    $publicKey = & $OpenSslPath pkey -in $privateKey -pubout 2>$null
    if ($LASTEXITCODE -ne 0) { throw 'Could not read the local RSA key.' }
    ($publicKey -join "`n") | gh variable set ENGINE_TOKEN_RECIPIENT_PUBLIC_KEY --repo $repository --env production
    if ($LASTEXITCODE -ne 0) { throw 'Could not configure the public key in the Engine production environment.' }
    Write-Output 'Public key configured. The private key remains on this computer.'
    return
}

if (-not (Test-Path -LiteralPath $privateKey -PathType Leaf)) {
    throw 'Local private key not found. Use the same Windows account and computer that ran -Prepare.'
}
$runJson = gh run view $RunId --repo $repository --json workflowName,conclusion,headBranch
if ($LASTEXITCODE -ne 0) { throw 'Could not verify the production run.' }
$run = $runJson | ConvertFrom-Json
if ($run.workflowName -ne $workflow -or $run.conclusion -ne 'success' -or $run.headBranch -ne 'main') {
    throw 'The run must be a successful Engine production workflow on main.'
}

$downloadDirectory = Join-Path ([IO.Path]::GetTempPath()) ('novlearn-engine-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $downloadDirectory | Out-Null
$encrypted = Join-Path $downloadDirectory 'engine-token.oaep'
try {
    gh run download $RunId --repo $repository --name engine-production-token --dir $downloadDirectory
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $encrypted -PathType Leaf)) {
        throw 'Encrypted token artifact was not found or has expired.'
    }
    $token = & $OpenSslPath pkeyutl -decrypt -inkey $privateKey -in $encrypted `
        -pkeyopt rsa_padding_mode:oaep -pkeyopt rsa_oaep_md:sha256 -pkeyopt rsa_mgf1_md:sha256 2>$null
    if ($LASTEXITCODE -ne 0 -or $token -isnot [string] -or $token -cnotmatch '^[0-9a-f]{64}$') {
        throw 'Could not decrypt a valid production token with the local key.'
    }
    Set-Clipboard -Value $token
    Write-Output 'Engine production token copied to the clipboard without displaying it.'
} finally {
    $token = $null
    if (Test-Path -LiteralPath $encrypted) {
        Remove-Item -LiteralPath $encrypted -Force
    }
    [IO.Directory]::Delete($downloadDirectory)
}
