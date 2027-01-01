# Compila soltanto la versione alternativa, in entrambe le lingue.
# [CONSEGNA] identifica l'inglese; [STUDIO] l'italiano.
# Gli originali, conservati come [ARCHIVIO], non vengono toccati.
# Uso: powershell -File compila_discussione.ps1
param([string]$Python = "")
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    if (-not $Python) {
        $Python = Join-Path $PSScriptRoot '../../progetto/.venv/Scripts/python.exe'
        if (-not (Test-Path -LiteralPath $Python)) { $Python = 'python' }
    }
    & $Python dati_discussione.py
    if ($LASTEXITCODE -ne 0) { throw 'Verifica dei dati fallita.' }
    New-Item -ItemType Directory -Force -Path build,../pdf | Out-Null
    foreach ($nome in @('Slide_AGT_Discussione_IT', 'Slide_AGT_Discussione')) {
        foreach ($passata in 1..2) {
            # MiKTeX puo scrivere avvisi non fatali su stderr: il risultato
            # dipende dall'exit code, non dal canale usato per il messaggio.
            $avvio = New-Object System.Diagnostics.ProcessStartInfo
            $avvio.FileName = (Get-Command pdflatex).Source
            $avvio.Arguments = "-interaction=nonstopmode -halt-on-error -output-directory=build $nome.tex"
            $avvio.WorkingDirectory = $PSScriptRoot
            $avvio.UseShellExecute = $false
            $avvio.CreateNoWindow = $true
            $avvio.RedirectStandardOutput = $true
            $avvio.RedirectStandardError = $true
            $processo = New-Object System.Diagnostics.Process
            $processo.StartInfo = $avvio
            [void]$processo.Start()
            $stdout = $processo.StandardOutput.ReadToEndAsync()
            $stderr = $processo.StandardError.ReadToEndAsync()
            $processo.WaitForExit()
            $console = $stdout.GetAwaiter().GetResult() + "`n" + $stderr.GetAwaiter().GetResult()
            [System.IO.File]::WriteAllText((Join-Path $PSScriptRoot "build/$nome.console"), $console)
            if ($processo.ExitCode -ne 0) { throw "Errore LaTeX: leggere build/$nome.console" }
            $processo.Dispose()
        }
        $overfull = @(Select-String -LiteralPath "build/$nome.log" -Pattern 'Overfull').Count
        if ($overfull -gt 0) { throw "$nome contiene $overfull overfull: correggere prima della consegna." }
        $destinazione = if ($nome -eq 'Slide_AGT_Discussione') { "[CONSEGNA] $nome.pdf" } else { "[STUDIO] $nome.pdf" }
        Copy-Item -LiteralPath "build/$nome.pdf" -Destination "../pdf/$destinazione" -Force
        Write-Output "OK $destinazione (0 overfull)"
    }
} finally { Pop-Location }
