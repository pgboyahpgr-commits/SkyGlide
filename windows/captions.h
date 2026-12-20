// Independent click-through surface. No application focus or input ticket needed.
namespace Captions {
using namespace Gdiplus;
Ink::Layer surface;
wstring leftLabel,rightLabel,note;
void clear(){
 KillTimer(bar,12);
 surface.hide();
 surface.release();
 leftLabel.clear();rightLabel.clear();note.clear();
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
 {
 Bitmap bmp(w,h,4*w,PixelFormat32bppPARGB,(BYTE*)surface.bits);
 Graphics g(&bmp);
 g.Clear(Color(0,0,0,0));g.SetSmoothingMode(SmoothingModeAntiAlias);
 g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
 SolidBrush black(Color(248,7,13,22)),white(Color(255,255,255,255));
 Pen line(Color(245,7,13,22),2.f);
 StringFormat fmt;fmt.SetAlignment(StringAlignmentCenter);fmt.SetLineAlignment(StringAlignmentCenter);
 fmt.SetFormatFlags(StringFormatFlagsNoWrap);fmt.SetTrimming(StringTrimmingEllipsisCharacter);
 float height=min(h*.38f,w*.128f);
 auto pill=[&](const wstring& s,float cx,float cy,float limit){
   Font font(L"Segoe UI",height*.42f,FontStyleBold,UnitPixel);
   RectF bounds;
   g.MeasureString(s.c_str(),-1,&font,PointF(0,0),&bounds);
   float width=min(limit,bounds.Width+height*.7f),x=cx-width/2,y=cy-height/2;
   GraphicsPath p;p.AddArc(x,y,height,height,90.f,180.f);
   p.AddArc(x+width-height,y,height,height,270.f,180.f);p.CloseFigure();
   g.FillPath(&black,&p);
   g.DrawString(s.c_str(),-1,&font,RectF(x+8,y,width-16,height),&fmt,&white);
 };
 if(!rightLabel.empty()){
   g.DrawLine(&line,w*.21f,h*.27f,w*.79f,h*.27f);
   pill(leftLabel,w*.21f,h*.27f,w*.41f);pill(rightLabel,w*.79f,h*.27f,w*.41f);
 }
 if(!note.empty())pill(note,w*.5f,h*(rightLabel.empty()?.5f:.74f),w*.94f);
 }
 if(!surface.present((d.left+d.right-w)/2,(d.top+d.bottom-h)/2)||!SetTimer(bar,12,30000,nullptr)){clear();return false;}
 return true;
}
}
