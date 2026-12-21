// Independent click-through surface. No application focus or input ticket needed.
namespace Captions {
using namespace Gdiplus;
Ink::Layer surface;
ARGB inkColor=0xffffffffu,background=0xf8070d16u;
wstring leftLabel,rightLabel,note;
ULONGLONG started=0;
POINT origin{};
bool writingPair=false;
void clear(){
 KillTimer(bar,13);
 KillTimer(bar,12);
 surface.hide();
 surface.release();
 leftLabel.clear();rightLabel.clear();note.clear();
}
bool render(float progress){
 int w=surface.w,h=surface.h;
 if(!surface.bits)return false;
 {
 Bitmap bmp(w,h,4*w,PixelFormat32bppPARGB,(BYTE*)surface.bits);
 Graphics g(&bmp);
 g.Clear(Color(0,0,0,0));g.SetSmoothingMode(SmoothingModeAntiAlias);
 g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
 SolidBrush black{Color(background)},white{Color(inkColor)};
 Pen line(Color(245,7,13,22),2.f);
 StringFormat fmt;fmt.SetAlignment(StringAlignmentCenter);fmt.SetLineAlignment(StringAlignmentCenter);
 fmt.SetFormatFlags(StringFormatFlagsNoWrap);fmt.SetTrimming(StringTrimmingEllipsisCharacter);
 float height=min(h*.38f,w*.128f);
 auto pill=[&](const wstring& s,float cx,float cy,float limit){
   Font font(L"Segoe UI",height*.42f,FontStyleBold,UnitPixel);
   RectF bounds;
   g.MeasureString(s.c_str(),-1,&font,PointF(0,0),&bounds);
   float width=min(limit,max(height,bounds.Width+height*.7f)),x=cx-width/2,y=cy-height/2;
   GraphicsPath p;p.AddArc(x,y,height,height,90.f,180.f);
   p.AddArc(x+width-height,y,height,height,270.f,180.f);p.CloseFigure();
   g.FillPath(&black,&p);
   // Clip the ink sweep, keeping the pill and text layout stable.
   auto state=g.Save();
   if(progress<1&&((cy>h*.4f)!=writingPair))
    g.SetClip(RectF(x,y,width*progress,height));
   g.DrawString(s.c_str(),-1,&font,RectF(x+8,y,width-16,height),&fmt,&white);g.Restore(state);
 };
 if(!rightLabel.empty()){
   g.DrawLine(&line,w*.21f,h*.27f,w*(.21f+.58f*(writingPair?progress:1.f)),h*.27f);
   pill(leftLabel,w*.21f,h*.27f,w*.41f);pill(rightLabel,w*.79f,h*.27f,w*.41f);
 }
 if(!note.empty())pill(note,w*.5f,h*(rightLabel.empty()?.5f:.74f),w*.94f);
 }
 return surface.present(origin.x,origin.y);
}
void tick(){
 float t=min(1.f,float(GetTickCount64()-started)/440.f);
 if(!render(t*(2-t))||t>=1)KillTimer(bar,13);
}
bool show(string left,string right){
 if(left.empty()||left.size()>384||right.size()>192)return false;
 MONITORINFO mi{sizeof mi};
 if(!GetMonitorInfo(MonitorFromWindow(bar,MONITOR_DEFAULTTONEAREST),&mi))return false;
 RECT d=mi.rcWork;
 int w=min(1760,int((d.right-d.left)*.84)),h=min(320,int((d.bottom-d.top)*.4));
 if(w<260||h<100||!surface.prepare(w,h))return false;
 if(right.empty())note=wide(left);
 else {leftLabel=wide(left);rightLabel=wide(right);}

 writingPair=!right.empty();
 origin={(d.left+d.right-w)/2,(d.top+d.bottom-h)/2};
 started=GetTickCount64();
 bool animate=!reduced&&SetTimer(bar,13,16,nullptr);
 if(!render(animate?.04f:1.f)||!SetTimer(bar,12,30000,nullptr)){clear();return false;}
 return true;
}
}
