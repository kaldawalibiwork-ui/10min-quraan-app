# go.sh الأزمنة...: يبني المشروع ويعرض لوحة لقطات
S=..; cd $S/ec; E=target/release/effectcraft-cli; sed "s#@A@#$S/ec/w#;s#@N@#${N:-4}#" scene.jsx > run.jsx; $E script run.jsx --empty --save-as $S/ec/film.ecproj 2>&1 | tail -3
mkdir -p fr; F=""; for t in "$@"; do F="$F fr/$t.png"; done; echo $@ | tr ' ' '\n' | xargs -P 3 -I{} $E render-frame --comp Film --time {} --max-side 960 --out fr/{}.png --project film.ecproj; $S/bl/e/bin/python $S/ap/sh.py f.jpg 360 640 5 $F
