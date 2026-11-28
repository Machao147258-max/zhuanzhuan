$ErrorActionPreference = 'Continue'
$env:JADX_OPTS = '-Xmx1800m'
$jadx = 'C:\jadx\jadx.bat'
$out = 'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19'
& $jadx -d "$out\jadx6" -j 4 --no-res 'F:\apk逆向,测试\转转\_analysis\dex_all\classes6.dex' *>> "$out\jadx6.log"
Write-Output "JADX6_EXIT=$LASTEXITCODE"
$n = (Get-ChildItem "$out\jadx6\sources" -Recurse -Filter '*.java' -ErrorAction SilentlyContinue | Measure-Object).Count
Write-Output "JADX6_FILES=$n"
& $jadx -d "$out\jadx3" -j 4 --no-res 'F:\apk逆向,测试\转转\_analysis\dex_all\classes3.dex' *>> "$out\jadx3.log"
Write-Output "JADX3_EXIT=$LASTEXITCODE"
$n3 = (Get-ChildItem "$out\jadx3\sources" -Recurse -Filter '*.java' -ErrorAction SilentlyContinue | Measure-Object).Count
Write-Output "JADX3_FILES=$n3"