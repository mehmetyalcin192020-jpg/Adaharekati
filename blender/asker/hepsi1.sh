cd ${CALISMA:-.}/as; export OMP_NUM_THREADS=1
for h in pantolon gomlek; do for t in gunner rusher heavy boss; do echo $t $h; done; done | xargs -P 4 -L1 sh -c '../venv/bin/python kumas.py $0 $1 2 60 2>&1 | grep -E "kayma|Error|line [0-9]" | sed "s/^/$0 /"'
