$files = Get-ChildItem -Path 'D:\汇总\lsp模块\test\src' -Recurse -Filter *.java | ForEach-Object { $_.FullName }
$files | Out-File -FilePath 'C:\Users\20751\Desktop\cyberstrikeai\tmp\workspace\conversations\adda55c5-fd88-4b8c-a321-776e21335c19\src_list.txt' -Encoding utf8
Write-Output ('COUNT=' + $files.Count)
