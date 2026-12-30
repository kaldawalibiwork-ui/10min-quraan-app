import sys,torch,librosa,warnings,glob;warnings.filterwarnings('ignore')
import transformers;transformers.logging.set_verbosity_error();transformers.utils.logging.disable_progress_bar()
from transformers import Wav2Vec2ForCTC,AutoProcessor
torch.set_num_threads(3);p=AutoProcessor.from_pretrained('../tts/pho');m=Wav2Vec2ForCTC.from_pretrained('../tts/pho').eval()
for f in sorted(sum((glob.glob(a) for a in sys.argv[1:]),[])):
    y,_=librosa.load(f,sr=16000)
    with torch.no_grad(): o=m(p(y,sampling_rate=16000,return_tensors='pt').input_values).logits
    print(f[2:-4],round(len(y)/16000,2),round(o.softmax(-1).max(-1).values.mean().item(),3),p.batch_decode(o.argmax(-1))[0],flush=True)
