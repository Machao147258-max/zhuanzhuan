$ErrorActionPreference = 'Continue'
$b = 'F:\apk逆向,测试\转转\_analysis\apk\lib\armeabi-v7a'
foreach ($f in 'libencryptlog.so','libhttpFileReader.so','libsignLib.so','libzz-logic.so','libweconvert.so','libengine.so') {
    Write-Output "=== $f ==="
    checksec.exe --file="$b\$f" 2>&1 | Select-Object -First 14
    Write-Output ''
}