$ErrorActionPreference = 'Continue'
$src = 'F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a'
$dst = 'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\bins'
New-Item -ItemType Directory -Force -Path $dst | Out-Null
$i = 0
Get-ChildItem -Path $src -Filter '*.so' -File -ErrorAction SilentlyContinue | ForEach-Object {
    $i++
    Copy-Item -LiteralPath $_.FullName -Destination "$dst\$($_.Name)" -Force
}
Write-Output "COPIED=$i"
Get-ChildItem $dst -Filter '*.so' | Select-Object Name, Length | Sort-Object Length | Format-Table -AutoSize | Out-String -Width 160