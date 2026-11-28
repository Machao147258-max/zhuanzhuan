
PID=3724
rm -f /data/local/tmp/memgrep.txt /data/local/tmp/mem.bin
for seg in 400020740000-400020776000 400020786000-400020792000 400020933000-400020936000; do
  OLDIFS=$IFS; IFS='-' read S E <<< "$seg"; IFS=$OLDIFS
  # skip if E<=S
  if [ "$E" -le "$S" ]; then continue; fi
  SZ=$(( E - S ))
  # grep via dd|strings|grep
  dd if=/proc/$PID/mem bs=4096 skip=$(( S / 4096 )) count=$(( SZ / 4096 + 1 )) 2>/dev/null | \
    grep -a -o -E 'SQLite format 3|PRAGMA key|sqlite3_key|SQLCipher|key=[^ ]{4,64}|passphrase|password =[^ ]{4,64}' >> /data/local/tmp/memgrep.txt
done
sort -u /data/local/tmp/memgrep.txt > /data/local/tmp/memgrep_uniq.txt 2>&1
wc -l /data/local/tmp/memgrep_uniq.txt
