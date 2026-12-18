// The compact controller is drawn by Win32, including its live microphone meter.
HWND dock;
// Logical pixels. The visible glyphs are small, but the two outer actions
// keep their full-height targets at every DPI. Hover never performs an action.
constexpr int dockWidth=186,dockHeight=44,dockMicEnd=50,dockActionStart=124;
enum class DockPart { None, Mic, Move, End, Action };
DockPart dockHot=DockPart::None;
constexpr DockPart dockPart(int x,int y,int w,int h,bool watch){
 if(w<=0||h<=0||x<0||y<0||x>=w||y>=h)return DockPart::None;
 if(x*dockWidth<dockMicEnd*w)return DockPart::Mic;
 if(x*dockWidth>=dockActionStart*w)return DockPart::Action;
 return watch&&y*2>=h?DockPart::End:DockPart::Move;
}
static_assert(dockPart(49,21,186,44,false)==DockPart::Mic&&dockPart(50,21,186,44,false)==DockPart::Move);
static_assert(dockPart(247,44,372,88,true)==DockPart::End&&dockPart(248,44,372,88,true)==DockPart::Action);
static_assert(dockPart(-1,0,186,44,true)==DockPart::None&&dockPart(186,0,186,44,true)==DockPart::None);
bool compactNative=false,dockBusy=false,dockWatch=false,dockLive=false,dockTalk=false,dockRead=false;
wstring dockStatus=L"SkyGlide",dockMessage=L"Click the mic to begin";
// Time-based spring adapted from Joyride VoiceBars (see NOTICE.txt).
// The Windows endpoint supplies one normalized envelope. A late display
// frame advances by the elapsed time rather than playing catch-up frames.
struct MeterSpring {
 float level=0,velocity=0,goal=0;
 ULONGLONG last=0;
 bool advance(ULONGLONG now){
  if(now<=last)return false;
  float dt=float(now-last)/52.f;
  last=now;
  float decay=exp(-dt),offset=level-goal,step=(velocity+offset)*dt;
  velocity=(velocity-step)*decay;
  level=goal+(offset+step)*decay;
  if(abs(level-goal)<.005f&&abs(velocity)<.005f){
   level=goal;velocity=0;return false;
  }
  return true;
 }
 void target(float next,ULONGLONG now){
  advance(now);
  if(next==0||abs(next-goal)>=.04f)goal=next;
 }
};
MeterSpring meter;
ULONGLONG lastLevel=0;
bool meterRunning=false;
void startMeter(){
 if(!meterRunning&&!reduced&&compactNative&&(meter.goal>0||meter.level>0)){
   meterRunning=SetTimer(bar,5,16,nullptr)!=0;
 }
}
bool compactLevel(int value){
 if(!compactNative)return false;
 if(!reduced&&listening){
  lastLevel=GetTickCount64();
  meter.target(clamp(value/65.f,0.f,1.f),lastLevel);
  startMeter();
 }
 return true;
}
void meterFrame(){
 const auto now=GetTickCount64();
 if(!listening||now-lastLevel>=145)meter.goal=0;
 bool moving=meter.advance(now);
 if(!compactNative||reduced||(!moving&&meter.goal==0)){
   meter={};KillTimer(bar,5);meterRunning=false;
 }
 if(compactNative)InvalidateRect(dock,nullptr,FALSE);
}
NOTIFYICONDATAW tray{};
void placeDock(){
 if(!compactNative)return;
 RECT r;GetWindowRect(bar,&r);int w=r.right-r.left,h=r.bottom-r.top;
 SetWindowRgn(dock,CreateRoundRectRgn(0,0,w+1,h+1,h,h),FALSE);
 SetWindowPos(dock,HWND_TOPMOST,r.left,r.top,w,h,SWP_NOACTIVATE|SWP_SHOWWINDOW);
}
void dockMenu(){
 POINT p;GetCursorPos(&p);HMENU m=CreatePopupMenu();
 AppendMenu(m,MF_STRING,1,L"Open SkyGlide\tCtrl+Shift+Space");
 AppendMenu(m,MF_STRING,2,L"Connections and settings");
 AppendMenu(m,MF_STRING,3,L"Move to this monitor");
 AppendMenu(m,MF_SEPARATOR,0,nullptr);
 AppendMenu(m,MF_STRING,4,L"Stop and mute");
 AppendMenu(m,MF_STRING,5,L"Quit SkyGlide");
 SetForegroundWindow(bar);
 int result=TrackPopupMenu(m,TPM_RETURNCMD|TPM_RIGHTBUTTON,p.x,p.y,0,bar,nullptr);
 DestroyMenu(m);
 if(result==1)event("focus");
 if(result==2)event("preferences");
 if(result==3){
  MONITORINFO mi{sizeof mi};GetMonitorInfo(MonitorFromPoint(p,MONITOR_DEFAULTTONEAREST),&mi);
  RECT r;GetWindowRect(bar,&r);
  SetWindowPos(bar,HWND_TOPMOST,(mi.rcWork.left+mi.rcWork.right-r.right+r.left)/2,mi.rcWork.top+12,0,0,SWP_NOSIZE|SWP_NOACTIVATE);
  event("layout");
 }
 if(result==4){halt();event("stop");}
 if(result==5)PostMessage(bar,WM_CLOSE,0,0);
}
// Application mark is the same multi-resolution resource as Explorer and Setup.
// The installed app and tray retain the original folded-wing identity.
HICON wingIcon(int pixels){
 // Keep one handle per supported DPI size instead of loading one per meter tick.
 static const int sizes[]={16,20,24,32,40,48,64,128,256};
 static HICON cache[9]{};
 int slot=0;while(slot<8&&sizes[slot]<pixels)++slot;
 if(!cache[slot])cache[slot]=reinterpret_cast<HICON>(LoadImageW(GetModuleHandleW(nullptr),
    MAKEINTRESOURCEW(1),IMAGE_ICON,sizes[slot],sizes[slot],0));
 return cache[slot];
}
void registerTray(){
 HICON small=wingIcon(GetSystemMetrics(SM_CXSMICON)),large=wingIcon(GetSystemMetrics(SM_CXICON));
 if(!small)small=LoadIcon(nullptr,IDI_APPLICATION);
 SendMessage(bar,WM_SETICON,ICON_SMALL,(LPARAM)small);
 SendMessage(bar,WM_SETICON,ICON_BIG,(LPARAM)(large?large:small));
 tray.cbSize=sizeof tray;tray.hWnd=bar;tray.uID=11;tray.uFlags=NIF_ICON|NIF_TIP|NIF_MESSAGE;
 tray.uCallbackMessage=WM_APP+44;tray.hIcon=small;
 lstrcpyW(tray.szTip,L"SkyGlide · Right-click for settings");
 Shell_NotifyIconW(NIM_ADD,&tray);
}
bool dockCanStop(){return listening||dockBusy||dockWatch;}
const wchar_t* dockStateLabel(){
 if(dockRead)return L"Reading";
 if(dockTalk)return L"Talking";
 if(dockLive)return L"Live view";
 if(dockWatch)return L"Watching";
 if(dockBusy)return L"Working";
 if(!listening)return L"Mic off";
 if(dockStatus==L"STARTING MICROPHONE")return L"Starting";
 if(dockMessage==L"Say that again")return L"Say again";
 if(dockMessage==L"Check microphone in Tools")return L"Check mic";
 if(dockStatus==L"STANDBY")return L"Standby";
 if(dockStatus==L"RECOGNIZING")return L"Heard you";
 return L"Listening";
}
const wchar_t* dockHint(){
 switch(dockHot){
 case DockPart::Mic:return listening?L"Mute mic":L"Enable mic";
 case DockPart::Move:return L"Drag to move";
 case DockPart::End:return L"End session";
 case DockPart::Action:return dockCanStop()?L"Stop + mute":L"Open panel";
 default:return L"";
 }
}
void paintDock(HWND h){
 using namespace Gdiplus;
 PAINTSTRUCT ps;HDC screen=BeginPaint(h,&ps);
 RECT r;GetClientRect(h,&r);int w=r.right,height=r.bottom;
 if(w<=0||height<=0){EndPaint(h,&ps);return;}
 HDC mem=CreateCompatibleDC(screen);auto bmp=CreateCompatibleBitmap(screen,w,height);auto old=SelectObject(mem,bmp);
 {
 Graphics g(mem);g.SetSmoothingMode(SmoothingModeAntiAlias);g.SetTextRenderingHint(TextRenderingHintClearTypeGridFit);
 g.ScaleTransform(w/float(dockWidth),height/float(dockHeight));
 g.Clear(Color(23,26,32));
 GraphicsPath outline;outline.AddArc(1,1,42,42,90.f,180.f);
 outline.AddArc(dockWidth-43,1,42,42,270.f,180.f);outline.CloseFigure();
 Pen edge(Color(65,73,83),1.f);g.DrawPath(&edge,&outline);

 // Original six-lobed companion. No imported image or indefinite ambient
 // animation: only measured input moves the listening halo, never the text.
 const float level=(listening&&!reduced)?clamp(meter.level,0.f,1.f):0.f;
 const float ox=26.f,oy=22.f;
 GraphicsPath glyph;
 glyph.AddBezier(14,22,12,18,15,13,20,13);
 glyph.AddBezier(20,13,22,8,29,8,32,13);
 glyph.AddBezier(32,13,38,12,41,18,37,23);
 glyph.AddBezier(37,23,39,29,34,34,29,32);
 glyph.AddBezier(29,32,25,37,18,35,17,29);
 glyph.AddBezier(17,29,12,29,11,25,14,22);
 glyph.CloseFigure();
 const bool overMic=dockHot==DockPart::Mic;
 if(overMic){SolidBrush ho(Color(50,58,71));g.FillEllipse(&ho,8,4,36,36);}
 if(listening){
  SolidBrush halo(Color(35+int(level*55),128,188,249));
  float radius=13.7f+level*3.f;
  g.FillEllipse(&halo,ox-radius,oy-radius,2*radius,2*radius);
 }
 LinearGradientBrush porcelain(Point(18,13),Point(31,32),
    listening?Color(250,253,255):Color(183,195,210),
    listening?Color(163,195,237):Color(113,130,153));
 g.FillPath(&porcelain,&glyph);
 SolidBrush eyes(Color(30,40,58));
 float gaze=(!reduced&&overMic)?-.75f:0.f;
 if(listening){
  g.FillEllipse(&eyes,20.7f+gaze,18.8f,3.4f,6.8f);
  g.FillEllipse(&eyes,28.1f+gaze,18.4f,3.4f,6.8f);
 }else{
  Pen resting(Color(42,54,75),1.65f);resting.SetLineCap(LineCapRound,LineCapRound,DashCapFlat);
  g.DrawLine(&resting,20.5f,22.f,23.6f,22.5f);
  g.DrawLine(&resting,28.f,22.4f,31.f,21.8f);
 }
 FontFamily family(L"Segoe UI");
 Font body(&family,13.f,FontStyleRegular,UnitPixel),caption(&family,10.f,FontStyleRegular,UnitPixel),button(&family,12.f,FontStyleRegular,UnitPixel);
 SolidBrush ink(Color(239,243,248)),muted(Color(181,193,200));
 StringFormat line;line.SetFormatFlags(StringFormatFlagsNoWrap);line.SetLineAlignment(StringAlignmentCenter);
 const bool hover=dockHot!=DockPart::None;
 g.DrawString(dockStateLabel(),-1,&body,RectF(46.f,hover?3.f:0.f,77.f,hover?22.f:44.f),&line,&ink);
 if(hover)g.DrawString(dockHint(),-1,&caption,RectF(46.f,23.f,77.f,15.f),&line,&muted);

 Pen divide(Color(64,71,80),1.f);g.DrawLine(&divide,124,13,124,31);
 if(dockHot==DockPart::Action){
  GraphicsPath shape;shape.AddArc(128,6,32,32,90.f,180.f);shape.AddArc(149,6,32,32,270.f,180.f);shape.CloseFigure();
  SolidBrush ho(Color(49,55,63));g.FillPath(&ho,&shape);
 }
 if(dockCanStop()){
  SolidBrush stopInk(Color(255,210,203));
  g.FillRectangle(&stopInk,135,19,7,7);
  g.DrawString(L"Stop",-1,&button,RectF(146.f,0.f,35.f,44.f),&line,&ink);
 }else{
  g.DrawString(L"Open",-1,&button,RectF(134.f,0.f,33.f,44.f),&line,&ink);
  Pen up(Color(183,194,205),1.3f);
  g.DrawLine(&up,168,24,171,21);g.DrawLine(&up,171,21,174,24);
 }
 }
 BitBlt(screen,0,0,w,height,mem,0,0,SRCCOPY);
 SelectObject(mem,old);DeleteObject(bmp);DeleteDC(mem);EndPaint(h,&ps);
}
DockPart dockPartAt(HWND h,LPARAM lp){
 RECT r;GetClientRect(h,&r);
 return dockPart(short(LOWORD(lp)),short(HIWORD(lp)),r.right,r.bottom,dockWatch);
}
LRESULT CALLBACK dockProc(HWND h,UINT msg,WPARAM wp,LPARAM lp){
 switch(msg){
 case WM_MOUSEACTIVATE:return MA_NOACTIVATE;
 case WM_ERASEBKGND:return 1;
 case WM_PAINT:paintDock(h);return 0;
 case WM_RBUTTONUP:dockMenu();return 0;
 case WM_MOUSEMOVE:{
  DockPart next=dockPartAt(h,lp);
  if(next!=dockHot){
   if(dockHot==DockPart::None){TRACKMOUSEEVENT t{sizeof t,TME_LEAVE,h,0};TrackMouseEvent(&t);}
   dockHot=next;InvalidateRect(h,nullptr,FALSE);
  }
  return 0;}
 case WM_MOUSELEAVE:case WM_CANCELMODE:dockHot=DockPart::None;InvalidateRect(h,nullptr,FALSE);return 0;
 case WM_SHOWWINDOW:if(!wp)dockHot=DockPart::None;break;
 case WM_LBUTTONDOWN:{
 switch(dockPartAt(h,lp)){
 case DockPart::Mic:event("dockMic");break;
 case DockPart::Action:
  if(dockCanStop()){
   // Revoke on the native side before waiting for the WebView to repaint.
   ++micEpoch;listening=false;meter={};halt();InvalidateRect(dock,nullptr,FALSE);event("stop");
  }else{SetForegroundWindow(bar);event("focus");}
  break;
 case DockPart::End:event("endSession");break;
 case DockPart::Move:ReleaseCapture();PostMessage(bar,WM_NCLBUTTONDOWN,HTCAPTION,0);break;
 default:break;
 }
 return 0;}
 }
 return DefWindowProc(h,msg,wp,lp);
}
void createDock(HINSTANCE inst){
 WNDCLASS wc{};wc.lpfnWndProc=dockProc;wc.hInstance=inst;wc.lpszClassName=L"GlideCueBar";wc.hCursor=LoadCursor(nullptr,IDC_HAND);RegisterClass(&wc);
 dock=CreateWindowEx(WS_EX_NOACTIVATE|WS_EX_TOOLWINDOW|WS_EX_TOPMOST,wc.lpszClassName,L"SkyGlide voice bar",WS_POPUP,0,0,dockWidth,dockHeight,bar,nullptr,inst,nullptr);
 registerTray();
}
