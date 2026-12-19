import {KokoroTTS} from 'kokoro-js'
const tts=await KokoroTTS.from_pretrained('onnx-community/Kokoro-82M-v1.0-ONNX',{dtype:'q8',device:'cpu'})
const lines=['Meet Sky Glide. A little help, right where you are.','On Android, ask, what is eighteen times four?','Seventy two. Even when you’re offline.','Want to open the camera? You get the final say.','On Windows, say, snap this window left.','Tap Stop when you’re done.','Try Sky Glide on Android and Windows.']
for (let i=0;i<lines.length;i++) {
 const wav=await tts.generate(lines[i],{voice:'af_heart',speed:1.04})
 wav.save('s'+i+'.wav')
 console.log(i,wav.audio.length/24000)
}
