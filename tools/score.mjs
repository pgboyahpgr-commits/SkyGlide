import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
const rate=44100,len=rate*26,track=new Float32Array(len*2)
function note(midi,start,gain,pan,pad=false){
 const omega=2*Math.PI*440*2**((midi-69)/12)
 for(let j=0;j<rate*5.5;j++){
  const i=j+Math.round(rate*start)
  if(i>=len)break
  const t=j/rate,x=t*omega
  const tone=pad?(.6*Math.sin(x)+.4*Math.sin(x*1.002)+.12*Math.sin(x*2))*Math.sin(Math.PI*t/5.5)**2:
    (Math.sin(x)+.32*Math.sin(2.001*x)*Math.exp(-2*t)+.1*Math.sin(3.01*x)*Math.exp(-5*t))*(1-Math.exp(-115*t))*Math.exp(-1.65*t)
  track[i*2]+=tone*gain*(1-pan)
  track[i*2+1]+=tone*gain*(1+pan)
 }
}
const chords=[[38,57,61,64,66,69],[33,52,59,61,64,68],[35,54,57,62,66,73],[31,50,57,59,62,69],[38,54,57,61,64,66],[33,52,59,61,64,68],[31,50,57,59,62,69],[38,54,57,61,64,74]]
for(let [i,chord] of chords.entries()){
 let t=i*3.125
 chord.slice(0,4).forEach((m,j)=>note(m,t,.041,.2*Math.cos(j*2),true))
 ;[1,3,4,5,2].forEach((j,k)=>{
   const pos=t+[0,.06,.78,1.56,2.34][k]
   note(chord[j],pos,k===3?.052:.042,.32*Math.sin(j))
   note(chord[j],pos+.38,.009,-.35*Math.sin(j))
 })
}
for(let i=0;i<track.length;i++)track[i]*=Math.min(1,(track.length-i)/(rate*5))
fs.writeFileSync('score.f32',Buffer.from(track.buffer))
const cues=[.52,4.6,8.18,11.65,15.65,19.55,22.45]
execFileSync(process.env.FFMPEG||'ffmpeg',['-loglevel','error','-y','-f','f32le','-ar','44100','-ac','2','-i','score.f32',...cues.flatMap((_,i)=>['-i','s'+i+'.wav']),'-filter_complex',
 cues.map((t,i)=>'['+(i+1)+':a]highpass=f=80,adelay='+Math.round(t*1000)+':all=1[v'+i+'];').join('')+
 '[0:a]volume=0.7[m];[m]'+cues.map((_,i)=>'[v'+i+']').join('')+'amix=inputs=8:normalize=0,loudnorm=I=-16:TP=-1.8:LRA=8','-ar','48000','-b:a','192k','mix.m4a'])
