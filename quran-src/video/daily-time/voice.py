import supertonic,soundfile as sf,numpy as np,sys,librosa
B={1:["كَمْ سَاعَةٍ يَمُرُّ يَوْمُكَ، وَأَنْتَ تَتَنَقَّلُ بَيْنَ التَّطْبِيقَاتْ؟","كَمْ سَاعَةٍ يَمُرُّ يَوْمُكَ وَأَنْتَ تَتَنَقَّلُ بَيْنَ التَّطْبِيقَاتْ؟"],2:["وَمَتَى مَنَحْتَ كِتَابَ اللهْ، وَقْتًا مِنْ يَوْمِكْ؟"],3:["اِبْدَأْ بِخَمْسِ دَقَاءِقْ... وَاجْعَلْ لِلْقُرْآنِ مَوْعِدًا ثَابِتَا."]}
i=int(sys.argv[1]);sp={1:1.22,2:1.08,3:1.2}[i];t=supertonic.TTS(model_dir='st3',auto_download=False,intra_op_num_threads=1);st=t.get_voice_style('M4')
for a,x in enumerate(B[i]):
  for k in range(7 if i==1 else 12):
    np.random.seed(700*i+k);w,d=t.synthesize(x,st,lang='ar',total_steps=20,speed=sp);w=w.squeeze();y=librosa.resample(w,orig_sr=t.sample_rate*.95,target_sr=t.sample_rate)   # أخفض بنحو ٠٫٩ نصف درجة
    y,_=librosa.effects.trim(y,top_db=38);sf.write(f'd/{i}_{a}_{k:02d}.wav',y,t.sample_rate)
