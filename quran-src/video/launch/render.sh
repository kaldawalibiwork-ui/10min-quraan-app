# تصيير الفيلم: المقاطع السريعة بعينات حركة أكثر. render.sh العرض
S=..; cd $S/ec; E=target/release/effectcraft-cli; O=$1; mkdir -p $O
for N in 0 14; do sed "s#@A@#$S/ec/w#;s#@N@#14#;$([ $N = 0 ] && echo 's#shutterAngle: 180#shutterAngle: 0#')" scene.jsx > run$N.jsx; $E script run$N.jsx --empty --save-as $S/ec/film$N.ecproj | tail -1; done
python3 - > jobs.txt <<'P'
C=[0,1.8,3.1,4.6,5.4,8.15,9.05,11.75,12.7,15.35,16.25,20]
J=[]
for k in range(len(C)-1):
    a,b=round(C[k]*30),round(C[k+1]*30);n=14 if k%2 else 0;step=12 if n==14 else 24
    for x in range(a,b,step):J.append((n,x,min(b,x+step)))
for n,a,b in J:print(n,a,b)
P
xargs -P 4 -L 1 bash -c 'N=$1;a=$2;b=$3;d='$O'/$(printf %04d $a); [ -e $d.ok ] || { mkdir -p $d; target/release/effectcraft-cli render --comp Film --project film$N.ecproj --start $(python3 -c "print($a/30)") --end $(python3 -c "print($b/30)") --format png --out $d/f.png >$d.log 2>&1 && [ $(ls $d | wc -l) = $((b-a)) ] && touch $d.ok; }' _ < jobs.txt
echo rendered $(ls $O/*.ok | wc -l) of $(wc -l < jobs.txt)
