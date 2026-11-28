$ErrorActionPreference = 'Continue'
$apk = 'D:\zzre\com.wuba.zhuanzhuan_12.13.0.apk'
$out = 'D:\zzre\_analysis\jadx'
$log = 'D:\zzre\_analysis\jadx.log'
"[START] " + (Get-Date -Format 'HH:mm:ss') | Out-File -FilePath $log -Encoding utf8
& 'D:\逆向工具\jadx\jadx-1.5.5\bin\jadx.bat' -d $out -j 8 --no-res $apk *>> $log
"[EXIT=$LASTEXITCODE] " + (Get-Date -Format 'HH:mm:ss') | Out-File -FilePath $log -Append -Encoding utf8
