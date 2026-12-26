cd ${CALISMA:-.}/as; export OMP_NUM_THREADS=1
for t in ${T:-rusher gunner heavy boss}; do (timeout 110 ../venv/bin/python giydir.py $t 2>&1 | grep -vE "Warning" | tail -2; ../venv/bin/python goster2.py ../shot/g-$t.jpg $t ${A:-25,205} $Z >/dev/null 2>&1) & done; wait; cd ../shot; ../venv/bin/python -c "
from PIL import Image
o=Image.new('RGB',(2030,1800))
for i,t in enumerate(['rusher','gunner','heavy','boss']):
    m=Image.open(f'g-{t}.jpg').resize((1015,900));o.paste(m,((i%2)*1015,(i//2)*900))
o.save('g.jpg',quality=88)"
