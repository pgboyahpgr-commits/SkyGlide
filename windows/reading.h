// Follow visible text locally. Never send extracted document text to the
// WebView, transcript, action engine or a model.
void displayPage(const RECT& box,const vector<Excerpt>& lines){
 RECT frame{};
 vector<RECT> masks;
 if(!watch.follow||!approved(watch)||GetForegroundWindow()!=watch.hwnd||
    !region(watch.hwnd,frame)||!EqualRect(&frame,&box)||protectedFocus()||
    !masksFor(watch.hwnd,frame,masks)||!masks.empty()){
  watch.page=0;Ink::clear();return;
 }
 vector<const Excerpt*> visible;
 for(auto& line:lines){
  if(GetAncestor(WindowFromPoint(line.at),GA_ROOT)!=watch.hwnd)continue;
  visible.push_back(&line);
 }
 sort(visible.begin(),visible.end(),[](auto a,auto b){
  return a->at.y==b->at.y?a->at.x<b->at.x:a->at.y<b->at.y;
 });
 vector<string> args(12);
 int count=0;
 for(auto line:visible){
  auto text=utf(line->text);
  if(find(args.begin(),args.end(),text)!=args.end())continue;
  args[3+count++]=text;
  if(count==3)break;
 }
 if(!count){watch.page=0;Ink::clear();return;}
 auto key=hash<string>{}(args[3]+"\n"+args[4]+"\n"+args[5]);
 if(key==watch.page&&Ink::active()&&same())return;
 if(!approved(watch)||GetForegroundWindow()!=watch.hwnd||protectedFocus()){Ink::clear();return;}
 bound=watch.hwnd;boundPid=watch.pid;boundTitle=watch.pinnedTitle;area=box;
 ++ticket;liveTicket=watch.version;armed=false;
 watch.page=Ink::startNotes(args)?key:0;
}
