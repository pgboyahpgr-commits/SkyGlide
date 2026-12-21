// Local routing only. A hypothesis never holds a native ticket or submits text.
const Routing=(()=>{
 const privateView=/\b(outlook|mail|email|messages?|inbox|gmail|whats ?app|teams|discord|slack|telegram|signal|messenger|chats?|direct messages?|banking|security|windows defender)\b/i
 const secrets=/\b(pass(?:word|phrase|code)|credentials?|api[ _-]?key|one.time (?:password|code)|otp|pin code|secret|auth(?:orization)? token|private key|security code|recovery (?:key|phrase)|bearer |sk-[\w-]{8}|gh[pousr]_[\w]{8}|github_pat_|AKIA[A-Z0-9]{12})|(?:\d[ -]?){13,19}/i
 const sensitive=/\b(send|post|publish|share|upload|order|subscribe|donate|bid|book|erase|empty|wipe|execute|approve|authorize|apply changes|update account|save changes|change password|buy|pay|purchase|checkout|transfer|subscribe|delete|remove|overwrite|replace|discard|format disk|install|uninstall|allow|reset|sign in|login|submit|confirm|accept|run as|grant|security|firewall|permissions?)\b/i
 const neutral=/^(edit|file|settings|open|new|new document|new file|new folder|downloads|browse|next|previous|search|home|back|next page|previous page|help|zoom in|zoom out|refresh|library|history tab|view|sort|menu|more options|expand|collapse|next tab|previous tab|find|play|pause|filter|filters|close menu|cancel|new tab|address bar|search box|clear search|more|show more|show less|overview|details|sort by|favorites|bookmarks|all apps|documents|pictures|videos|music|this pc|desktop|folders|up one level|zoom|full screen|exit full screen|mute|unmute|restart playback)$/i
 const directSend=/^send (?:this |the )?(?:email|mail|message)[.!?]*$/i
 function timer(text){
  const value=text.toLowerCase().replace(/[.!?]+$/,'').match(/^(?:(?:set|start) (?:a |an )?)?(?:timer (?:for )?)?(\d{1,5}|one|two|three|four|five|six|seven|eight|nine|ten|fifteen|twenty|thirty|sixty)[ -](second|minute|hour)s?(?: timer)?$/)
  if(!value||!/(?:^| )timer\b/i.test(text))return 0
  const n=Number(value[1])||({one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,nine:9,ten:10,fifteen:15,twenty:20,thirty:30,sixty:60})[value[1]]
  const seconds=n*({second:1,minute:60,hour:3600})[value[2]]
  return seconds>=1&&seconds<=86400?seconds:0
 }
 function steer(text){
  const m=text.trim().match(/^(?:(?:wait|actually|instead|no)[, .!]+)?(?:(?:put|move|do|snap) (?:it |this |that )?)?(?:(?:to|on) )?(?:the )?(left|right)(?: side)?[.!?]*$/i)
  return m?'snap '+m[1].toLowerCase():''
 }
 function normal(text){
  if(/^(?:type|write|search for|google|label|note) /i.test(text))return text
  if(directSend.test(text))return 'click Send'
  return text.replace(/^where['’]s /i,'where is ').replace(/^where can i find /i,'where is ')
 }
 // A decoder can repeat a high-confidence phrase long after a short sound.
 // Screen and keyboard input never go through this speech-only filter.
 function looped(q){
  const words=q.toLowerCase().match(/[\p{L}\p{N}]+/gu)||[]
  for(let size=1;size<=8&&size*3<=words.length;size++){
   let repeated=0
   for(let i=size;i<words.length;i++){
    repeated=words[i]===words[i-size]?repeated+1:0
    if(repeated>=size*2)return true
   }
  }
  return false
 }
 function noise(text){
  const q=text.trim()
  return !q||q.length>500||q.split(/\bthen\b/i).some(looped)||secrets.test(q)||/^(?:\[.*\]|\(.*\)|[♪♫]+|thank you(?: for watching)?|subtitles by .*)[.!?]*$/i.test(q)||
   /\b(\w+)(?: +\1){4,}\b/i.test(q)||/[\u0000-\u001f\u202a-\u202e\u2066-\u2069]/.test(q)
 }
 return {privateView,sensitive,secrets,neutral,directSend,normal,steer,timer,noise}
})()
if(typeof module!=='undefined')module.exports=Routing
