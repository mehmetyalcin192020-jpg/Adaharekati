cd ${CALISMA:-.}/as; export OMP_NUM_THREADS=2
for t in ${T:-rusher gunner heavy boss}; do echo $t; done | xargs -P ${N:-2} -I{} sh -c '../venv/bin/python giydir.py {} 2>&1 | grep -E "Error|parça" ; ../venv/bin/python doku.py {} '${R:-4096}' 2>&1 | grep -E "Error|line [0-9]|üçgen|KB|bitti"'
