import {launch} from './shot.mjs';import {spawn} from 'child_process';import fs from 'fs';import path from 'path';import {pathToFileURL} from 'url';
const [,,a,b,out]=process.argv,A=+a,B=+b,S=8,FPS=30,U=pathToFileURL(path.resolve(process.env.PAGE)).href;
const br=await launch();const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{console.error(e);process.exit(1)});
await p.goto(U);await p.evaluate(()=>ready);const FAST=await p.evaluate(()=>window.FAST||[]);
const cdp=await p.context().newCDPSession(p);
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate',String(FPS*S),'-i','-','-vf',`tmix=frames=${S}:weights='1 1 1 1 1 1 1 1',select='eq(mod(n,${S}),${S-1})',setpts=N/${FPS}/TB,scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p`,'-r',String(FPS),'-c:v','libx264','-preset','medium','-crf','15','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',out+'.tmp.mp4'],{stdio:['pipe','inherit','inherit']});
for(let f=A;f<B;f++){const fast=FAST.some(([x,y])=>f/FPS>=x-.02&&f/FPS<=y);for(let s=0;s<(fast?S:1);s++){const t=f/FPS+s*.45/(FPS*S);await p.evaluate(t=>{seek(t);return new Promise(r=>requestAnimationFrame(()=>r()))},t);
 const {data}=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:92,optimizeForSpeed:true});const B2=Buffer.from(data,'base64');for(let k=0;k<(fast?1:S);k++)if(!ff.stdin.write(B2))await new Promise(r=>ff.stdin.once('drain',r));}}
ff.stdin.end();const c=await new Promise(r=>ff.on('close',r));await br.close();if(c)process.exit(c);fs.renameSync(out+'.tmp.mp4',out);
