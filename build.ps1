# Build from an explicit list of public files. Never collect personal runtime files.
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    $assets = ('catalog.json customs.svg factory.svg ground-zero.svg index.html interchange.svg ' +
        'keyinfo.json lighthouse.svg maps.json quests.json prices.json reserve.svg shoreline.svg ' +
        'streets-of-tarkov.svg terminal.svg woods.svg').Split(' ')
    $argsList = foreach ($name in $assets) {
        '--add-data'
        (Resolve-Path -LiteralPath $name).Path + ';.'
    }
    python -m PyInstaller --onefile --noconfirm --log-level WARN --name RaidScope @argsList server.py
    if ($LASTEXITCODE) { throw 'PyInstaller failed.' }
    $target = New-Item -ItemType Directory -Force -Path dist/RaidScope
    $files = $assets + 'README.txt Start.cmd gallery.py releases.py server.py supplement.py updater.py'.Split(' ')
    foreach ($name in $files) { Copy-Item -LiteralPath $name -Destination $target.FullName -Force }
    Copy-Item -LiteralPath dist/RaidScope.exe -Destination $target.FullName -Force
    $allowed = $files + 'RaidScope.exe'
    $extra = Get-ChildItem -Force -LiteralPath $target.FullName | Where-Object { $_.Name -notin $allowed }
    if ($extra) { throw 'Use a clean dist/RaidScope folder without runtime data before packaging.' }
    Compress-Archive -LiteralPath $target.FullName -DestinationPath dist/RaidScope-Windows.zip -Force
} finally {
    Pop-Location
}
