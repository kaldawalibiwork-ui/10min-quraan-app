# fin.sh مجلد_الأجزاء الخرج: ضم الأجزاء، وتوهج خفيف، ثم النص المكتوب فوقها حادا، ثم الصوت
for c in $1/c*.mkv; do echo "file '$(realpath $c)'"; done > list.txt
# الضم أولا: خيار -r مع أجزاء mkv يجمد أول ٤٠ إطارا
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy j.mkv
ffmpeg -v error -y -i j.mkv -framerate 24 -i w/%04d.png -i ../app-clips/shatat.wav -filter_complex "[0:v]setpts=N/24/TB,format=gbrp,split=2[a][b];[b]scale=540:-2,curves=all='0/0 0.7/0 1/0.8',gblur=sigma=8,scale=1080:1920:flags=bicubic[b1];[a][b1]blend=all_mode=screen:all_opacity=0.25,curves=all='0/0 0.25/0.30 0.6/0.67 1/1',unsharp=5:5:0.3,vignette=PI/9,noise=alls=2:allf=t[v0];[1:v]format=gbrap[w];[v0][w]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset medium -crf 19 -maxrate 12M -bufsize 24M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 224k -shortest -movflags +faststart "$2"
