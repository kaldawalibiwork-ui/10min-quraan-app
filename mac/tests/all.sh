# كل الفحوص، ثلاثة معًا
cd "$(dirname "$0")/../../out"
go(){ r=$(perl -e 'alarm 78;exec @ARGV' ./run web/index.html ../mac/tests/$1.js shots $2 $3 </dev/null 2>&1 | tail -1 | cut -c1-420); echo "== $1 $r"; }
P="428 926"
go walk0 $P & go w1a $P & go w1b $P & wait
go w2a $P & go w2b $P & go walk3 $P & wait
go tal $P & go cty $P & go alp $P & wait
go cov0 $P & go cov1 $P & go cov2 $P & wait
go al $P & go lis $P & go tip $P & wait
go al2 1200 880 & go o11 $P & wait
go o1 $P & go o2 375 667 & wait
echo انتهى
