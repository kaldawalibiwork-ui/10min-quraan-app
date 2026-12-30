import supertonic,soundfile as sf,numpy as np,librosa
# عبارات التعليق بنموذج Supertonic، صوت M4 كالجزء الأول. ٧ تُقطع عند السكتات إلى 2 و3 و4، و٨ إلى 5 و6
B={1:"لَمْ يَكُنِ الْقُرْآنُ عِنْدَ الصَّحَابَةِ، مُجَرَّدَ آيَاتٍ تُقْرَأْ.",7:"بَلْ آيَاتٌ تُفْهَمْ... وَيُتَدَبَّرُ مَعْنَاهَا... وَيُعْمَلُ بِهَا.",8:"آيَةً بَعْدَ آيَةٍ... وَعِلْمٌ يَتْبَعُهُ عَمَلْ."}
t=supertonic.TTS(model_dir='st3',auto_download=False,intra_op_num_threads=1);st=t.get_voice_style('M4')
for i,x in B.items():
  for k in range(10):
    np.random.seed(900*i+k);w,d=t.synthesize(x,st,lang='ar',total_steps=20,speed=(1.0,1.08)[k%2]);y=librosa.resample(w.squeeze(),orig_sr=t.sample_rate*.95,target_sr=t.sample_rate)
    y,_=librosa.effects.trim(y,top_db=38);sf.write(f'{i}_{k:02d}.wav',y,t.sample_rate)
