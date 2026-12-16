// Included inside Ink. Notes share the click-through windows, capture
// suppression, session checks and cleanup used for the drawing layer.
bool paintNote(int index,float progress){
 const auto& item=items[index];
 auto& layer=layers[index];
 auto box=item.card;
 int w=box.right-box.left,h=box.bottom-box.top;
 if(!layer.prepare(w,h))return false;
 {
  Bitmap bmp(w,h,4*w,PixelFormat32bppPARGB,(BYTE*)layer.bits);
  Graphics g(&bmp);g.Clear(Color(0,0,0,0));
  g.SetSmoothingMode(SmoothingModeAntiAlias);
  g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
  float d=22*scale,x=2*scale,y=x,r=w-x,b=h-y,pad=17*scale;
  GraphicsPath card;
  card.AddArc(x,y,d,d,180,90);card.AddArc(r-d,y,d,d,270,90);
  card.AddArc(r-d,b-d,d,d,0,90);card.AddArc(x,b-d,d,d,90,90);card.CloseFigure();
  SolidBrush paper(Color(251,249,252,255)),body(Color(18,34,54)),blue(Color(32,98,187));
  Pen border(Color(212,136,167,210),1.25f*scale);
  g.FillPath(&paper,&card);g.DrawPath(&border,&card);
  FontFamily ui(L"Segoe UI");
  Font tag(&ui,11*scale,FontStyleBold,UnitPixel),font(&ui,item.fontSize,FontStyleRegular,UnitPixel);
  auto title=L"SKYGLIDE   /   "+to_wstring(index+1)+L" OF "+to_wstring(items.size());
  g.DrawString(title.c_str(),-1,&tag,PointF(pad,10*scale),&blue);
  RectF textBox(pad,30*scale,w-2*pad,h-38*scale);
  // Reveal the already shaped text one line at a time, preserving clusters.
  if(progress<1){
   float line=font.GetHeight(&g);
   float t=progress*ceil(textBox.Height/line);
   int row=int(t);
   RectF full(textBox.X,textBox.Y,textBox.Width,row*line);
   Region clip(full);
   clip.Union(RectF(textBox.X,textBox.Y+row*line,textBox.Width*(t-row),line));
   g.SetClip(&clip);
  }
  g.DrawString(item.text.c_str(),-1,&font,textBox,nullptr,&body);
 }
 return layer.present(box.left,box.top);
}
bool noteLayout(vector<Item>& cards){
 MONITORINFO mi{sizeof mi};
 if(!GetMonitorInfo(MonitorFromWindow(bound,MONITOR_DEFAULTTONEAREST),&mi))return false;
 const auto& desk=mi.rcWork;
 auto u=[](int n){return int(round(n*scale));};
 int gap=u(10),width=min(u(344),int(desk.right-desk.left)-2*gap);
 if(width<u(195))return false;
 int right=desk.right-area.right-2*gap,left=area.left-desk.left-2*gap;
 bool outside=max(left,right)>=u(256);
 if(outside)width=min(width,max(left,right));
 int x=outside?(right>=left?area.right+gap:area.left-width-gap):min(area.right,desk.right)-width-gap;
 x=clamp(x,int(desk.left)+gap,int(desk.right)-width-gap);
 RECT panel{};GetWindowRect(bar,&panel);
 int top=desk.top+gap;
 if(panel.right>x&&panel.left<x+width&&panel.top<(desk.top+desk.bottom)/2)top=max(top,int(panel.bottom)+gap);
 int bottom=desk.bottom-gap;
 if(panel.right>x&&panel.left<x+width&&panel.top>=(desk.top+desk.bottom)/2)bottom=min(bottom,int(panel.top)-gap);
 Bitmap probe(1,1,PixelFormat32bppPARGB);
 Graphics g(&probe);g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
 FontFamily ui(L"Segoe UI");
 for(int size:{18,16,14}){
  Font font(&ui,size*scale,FontStyleRegular,UnitPixel);
  int height=0;
  for(auto& c:cards){
   RectF bounds{};
   INT fit=0;
   if(g.MeasureString(c.text.c_str(),-1,&font,RectF(0,0,width-34*scale,2000),nullptr,&bounds,&fit)!=Ok||
      fit<int(c.text.size()))return false;
   int h=int(ceil(bounds.Height))+u(46);
   c.card={x,height,x+width,height+h};c.fontSize=size*scale;
   height+=h+gap;
  }
  if(height-gap>bottom-top)continue;
  int y=clamp(int(area.top)+u(34),top,bottom-height+gap);
  for(auto& c:cards)OffsetRect(&c.card,0,y);
  return true;
 }
 return false;
}
void tick();
bool startNotes(const vector<string>& args){
 vector<Item> cards;
 DWORD cursor=0;
 for(int i=3;i<6;i++){
  if(args[i].empty())break;
  Item c;c.text=wide(args[i]);c.shape="note";
  if(c.text.empty()||c.text.size()>180||c.text.find_first_not_of(L" ")==wstring::npos)return false;
  for(auto ch:c.text)if(ch<32||(ch>=127&&ch<=159)||(ch>=0x2028&&ch<=0x202e)||(ch>=0x2066&&ch<=0x2069))return false;
  c.start=cursor;
  c.writeTime=250+min(1150,int(c.text.size())*14);
  cursor+=c.writeTime;
  cards.push_back(std::move(c));
 }
 if(cards.empty())return false;
 for(size_t i=3+cards.size();i<args.size();++i)if(!args[i].empty())return false;
 clear();scale=clamp(GetDpiForWindow(bound)/96.f,1.f,2.5f);
 if(!noteLayout(cards))return false;
 items=std::move(cards);began=GetTickCount();
 if(!SetTimer(bar,8,16,nullptr)){clear();return false;}
 tick();return active();
}
