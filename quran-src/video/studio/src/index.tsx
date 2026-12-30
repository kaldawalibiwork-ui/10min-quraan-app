import {registerRoot,Composition} from 'remotion';
import {Video} from './Video';
import sb from '../storyboard.json';
const D=Math.round(sb.scenes.reduce((a,s)=>a+s.duration,0)*sb.fps);
registerRoot(()=><Composition id="video" component={Video} durationInFrames={D} fps={sb.fps} width={sb.width} height={sb.height}/>);
