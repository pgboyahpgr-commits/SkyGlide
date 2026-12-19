// Remotion 4.0.550 • React 19.2.3. Render with --public-dir=website.
// Mux mix.m4a from score.mjs using FFmpeg, with -c copy -movflags +faststart.
import React from 'react'
import {AbsoluteFill,Composition,Img,registerRoot,staticFile,useCurrentFrame} from 'remotion'
const navy='#112449', blue='#2255cc', milk='#fffbf4'
const ease=(t,start,d=.65)=>1-(1-Math.max(0,Math.min(1,(t-start)/d)))**4
const row={display:'flex',alignItems:'center'}, center={...row,justifyContent:'center'}
const glass={background:'#ffffffed',boxShadow:'0 15px 45px #14306922',borderRadius:24}
const captions=[
 [.52,3.80,'Meet SkyGlide. A little help, right where you are.'],
 [4.6,7.8,'On Android, ask “What is eighteen times four?”'],
 [8.18,11,'Seventy-two. Even when you’re offline.'],
 [11.65,15.1,'Want to open the camera? You get the final say.'],
 [15.65,18.95,'On Windows, say “Snap this window left.”'],
 [19.55,21.65,'Tap Stop when you’re done.'],
 [22.45,25.7,'Try SkyGlide on Android and Windows.']
]
function Mark({size,style}){return <Img src={staticFile('glide.svg')} style={{width:size,height:size,...style}}/>}
function Wave({t}){
 return <div style={{...center,gap:6,height:55}}>{Array.from({length:9},(_,i)=><div key={i} style={{background:'#7df4d7',width:6,borderRadius:8,height:8+Math.abs(Math.sin(i*.85+t*9))*36*Math.sin((i+1)*.31)}}/>)}</div>
}
function Pill({children,dark=false,style}){
 return <div style={{...center,background:dark?navy:blue,borderRadius:60,padding:'15px 29px',fontSize:25,color:'white',fontWeight:700,...style}}>{children}</div>
}
function Title({title,accent,caption}){
 return <div style={{position:'absolute',left:92,top:188}}>
  <div style={{fontSize:21,letterSpacing:4,color:blue,fontWeight:700}}>{caption}</div>
  <div style={{fontWeight:700,fontSize:78,letterSpacing:-4.3,lineHeight:1.02,marginTop:24}}>{title}</div>
  <div style={{fontSize:91,fontFamily:'Air',fontStyle:'italic',color:'#193f88',letterSpacing:-4,lineHeight:1.14}}>{accent}</div>
 </div>
}
function Phone({t}){
 const review=t>11.2,done=ease(t,8,.5),show=ease(t,12.7,.4)
 const ask=review?'Open camera':'18 times 4'
 return <>
 <Title key={review?'cam':'math'} caption={review?'02    /    REVIEW':'01    /    ANDROID'} title={review?'Check first.':'Quick maths.'} accent={review?'Then tap.':'Even offline.'}/>
 <div style={{position:'absolute',left:95,top:441,...row,gap:18}}>
 <Mark size={43}/><span style={{fontSize:30}}>{review?'You decide what opens.':'No API key needed.'}</span></div>
 <div style={{position:'absolute',top:39,right:169,width:362,height:565,borderRadius:52,background:milk,border:'9px solid #122039',overflow:'hidden',boxShadow:'0 35px 55px -18px #153d7f66',transform:'perspective(1200px) rotateY('+(-8+ease(t,4,2)*8)+'deg) translateY('+(4*Math.sin(t*2))+'px)'}}>
 <div style={{height:213,position:'relative',background:'linear-gradient(#98d4ff,#ffe3c4)',overflow:'hidden'}}>
 <div style={{fontWeight:700,fontSize:23,padding:20,letterSpacing:-1}}>SkyGlide</div>
 <div style={{position:'absolute',width:55,height:55,background:'#fff3c3',borderRadius:'50%',top:61,left:238}}/>
 {['#abc7e6','#7797ce',milk].map((color,i)=><div key={color} style={{position:'absolute',width:560,height:180,borderRadius:'50%',left:i===1?-25:-170,top:120+i*27,transform:'rotate('+(i===1?-8:8)+'deg)',background:color}}/>)}
 <Mark size={104} style={{position:'absolute',top:55+4*Math.sin(t*3),left:120,filter:'drop-shadow(0 9px 16px #1e429744)'}}/>
 </div>
 <div style={{textAlign:'center',fontSize:36,letterSpacing:-1.6,fontWeight:700}}>Hi, I’m Glide.</div>
 <div style={{...glass,margin:'20px 17px 12px',padding:'19px 20px',fontSize:25}}>
 <div style={{height:39}}>{ask.slice(0,Math.floor(ask.length*Math.min(1,Math.max(0,(t-(review?11.4:5.35))/1.25))))}</div>
 <div style={{...row,justifyContent:'space-between',color:blue,fontSize:19,marginTop:10}}>◇  Auto  ⌄<Pill style={{width:45,height:45,padding:0}}>↑</Pill></div></div>
 {review?<div style={{opacity:show,textAlign:'center',fontSize:25,transform:'translateY('+(1-show)*14+'px)'}}>Open Camera?<div style={{...center,marginTop:12,gap:18}}><Pill style={{transform:'scale('+(1+.05*Math.sin(t*7))+')'}}>Confirm</Pill>Cancel</div></div>:
 <div style={{textAlign:'center',fontSize:48,fontWeight:700,letterSpacing:-2,opacity:done,transform:'scale('+(.8+done*.2)+')',color:blue}}>18 × 4 = 72</div>}
 <Tap age={t-7.63} x={284} y={366}/>
 </div></>
}
function Tap({age,x,y}){
 if(age<0||age>.68)return null
 const k=age/.68
 return <div style={{position:'absolute',left:x-21,top:y-21,width:42,height:42,borderRadius:'50%',background:'#73b9ff66',boxShadow:'0 0 0 3px white',opacity:1-k,transform:'scale('+(.4+k*1.5)+')'}}/>
}
function Desktop({t}){
 const snap=ease(t,18.2,.7),stop=ease(t,20.04,.25)
 return <>
 <Title caption="03    /    WINDOWS" title="Snap a" accent="window left."/>
 <div style={{position:'absolute',right:65,top:109,width:580,height:358,background:'linear-gradient(145deg,#3065cb,#94d6ef)',borderRadius:25,border:'9px solid '+navy,overflow:'hidden',boxShadow:'0 22px 60px #14306944'}}>
 <div style={{...glass,width:396-snap*129,position:'absolute',left:90-80*snap,top:49-38*snap,height:242+75*snap,borderRadius:13,padding:'22px 23px'}}>
 <div style={{fontSize:23,fontWeight:700,marginBottom:30}}>Meeting notes</div>
 {[.92,.76,.82,.5].map(w=><div key={w} style={{marginTop:16,height:10,width:100*w+'%',borderRadius:30,background:'#b8cee7'}}/>)}
 </div></div>
 <div style={{...row,position:'absolute',right:116,top:416,width:475,height:90,borderRadius:60,padding:18,background:'#131e37',gap:16,color:'white',boxShadow:'0 12px 27px #14306955'}}>
 <Mark size={53}/><b style={{fontSize:26,flex:1}}>{stop?'Mic off':'Listening'}</b>{!stop&&<Wave t={t}/>}<Pill style={{padding:'11px 19px',fontSize:22,background:stop?'#415470':'#b43943'}}>{stop?'Speak':'Stop'}</Pill></div>
 <Tap age={t-19.97} x={1096} y={461}/>
 </>
}
function Film(){
 const t=useCurrentFrame()/24, first=t<4.15,last=t>=22
 const start=first?0:t<15.38?4.15:last?22:15.38,end=first?4.15:t<15.38?15.38:last?27:22
 const enter=ease(t,start,.76),exit=ease(t,end-.32,.32)
 const caption=captions.find(([a,b])=>t>=a&&t<b)?.[2]
 return <AbsoluteFill style={{fontFamily:'Glide',background:milk,color:navy}}>
 <style>{'@font-face{font-family:Glide;src:url('+staticFile('DMSans_400Regular.woff')+')}@font-face{font-family:Glide;font-weight:700;src:url('+staticFile('DMSans_700Bold.woff')+')}@font-face{font-family:Air;font-style:italic;src:url('+staticFile('Fraunces_400Regular_Italic.woff')+')}'}</style>
 <Img src={staticFile('skyscape.webp')} style={{width:'100%',height:'100%',objectFit:'cover',transform:'scale('+(1.1+.045*Math.sin(t*.2))+') translateX('+Math.sin(t*.32)*25+'px)'}}/>
 <AbsoluteFill style={{background:first||last?'linear-gradient(#ffffff44,#fffaf288)':'linear-gradient(110deg,#fffdf7f2,#e2f2ffc4)'}}/>
 <AbsoluteFill style={{opacity:(1-exit)*(.44+enter*.56),transform:'translateY('+((1-enter)*44-exit*47)+'px)'}}>
 {first||last?<div style={{...center,flexDirection:'column',height:623}}>
 <Mark size={155} style={{filter:'drop-shadow(0 21px 24px #113f9844)',transform:'translate('+(-205*(1-enter))+'px,'+Math.sin(t*2.5)*6+'px) rotate('+(-32*(1-enter)+Math.sin(t*2)*5)+'deg)'}}/>
 <div style={{fontSize:123,fontWeight:700,letterSpacing:-7,lineHeight:1.19}}>SkyGlide</div>
 <div style={{fontFamily:'Air',fontStyle:'italic',fontSize:62,letterSpacing:-2,color:'#173b70'}}>{last?'Android + Windows':'Your devices, by voice.'}</div>
 {last&&<Pill dark style={{marginTop:27}}>skyglide.pages.dev</Pill>}
 </div>:t<15.38?<Phone t={t}/>:<Desktop t={t}/>}
 </AbsoluteFill>
 {caption&&<div style={{...center,position:'absolute',bottom:44,width:'100%'}}><div style={{color:'white',fontSize:30,padding:'11px 26px',borderRadius:17,background:'#0c1937f5'}}>{caption}</div></div>}
 </AbsoluteFill>
}
registerRoot(()=> <Composition id="SkyGlide" width={1280} height={720} fps={24} durationInFrames={624} component={Film}/>)
