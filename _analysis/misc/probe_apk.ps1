$ErrorActionPreference = 'Continue'
$probe = @('F:\apk逆向,测试\转转\_analysis\apk', 'F:\apk逆向,测试\转转\_analysis', 'F:\apk逆向,测试\转转')
foreach ($p in $probe) {
    Write-Output "=== $p ==="
    if (Test-Path $p) {
        Get-ChildItem $p -Directory -ErrorAction SilentlyContinue | Select-Object -First 12 -ExpandProperty FullName
        $so = Get-ChildItem $p -Filter '*.so' -File -Recurse -ErrorAction SilentlyContinue
        Write-Output ("SO_COUNT=" + @($so).Count)
        $so | Select-Object -First 8 -ExpandProperty FullName
    } else { Write-Output 'NOT_EXIST' }
}