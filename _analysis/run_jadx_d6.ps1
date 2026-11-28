$ErrorActionPreference = 'Continue'
$env:JADX_OPTS = '-Xmx1500m'
$jadx = 'D:\zz_tools\jadx\jadx-1.5.5\bin\jadx.bat'
$log = 'D:\zzre\_analysis\jadx_d6.log'
"[START] " + (Get-Date -Format 'HH:mm:ss') | Out-File -FilePath $log -Encoding utf8
& $jadx -d 'D:\zzre\_analysis\jadx_d6' -j 4 --no-res 'D:\zzre\_analysis\apk\classes6.dex' *>> $log
"[EXIT=$LASTEXITCODE] " + (Get-Date -Format 'HH:mm:ss') | Out-File -FilePath $log -Append -Encoding utf8
