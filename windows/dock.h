// The compact controller is drawn by Win32, including its live microphone meter.
HWND dock;
constexpr int dockWidth=176,dockHeight=52;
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
 if(!meterRunning&&!reduced&&compactNative&&(dockBusy||meter.goal>0||meter.level>0)){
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
 if(!compactNative||reduced||(!dockBusy&&!moving&&meter.goal==0)){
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
// The compact dock uses this mark only while idle; live microphone cues stay intact.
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
void paintDock(HWND h){
 using namespace Gdiplus;
 PAINTSTRUCT ps;HDC screen=BeginPaint(h,&ps);
 RECT r;GetClientRect(h,&r);int w=r.right,height=r.bottom;
 HDC mem=CreateCompatibleDC(screen);auto bmp=CreateCompatibleBitmap(screen,w,height);auto old=SelectObject(mem,bmp);
 {
 Graphics g(mem);g.SetSmoothingMode(SmoothingModeAntiAlias);g.SetTextRenderingHint(TextRenderingHintClearTypeGridFit);
 g.ScaleTransform(w/float(dockWidth),height/float(dockHeight));
 Color mint=listening?Color(120,249,210):Color(177,199,255);
 LinearGradientBrush bg(Point(0,0),Point(dockWidth,52),Color(32,43,62),Color(11,15,25));
 g.FillRectangle(&bg,0,0,dockWidth,dockHeight);
 SolidBrush accent(mint),dark(Color(14,27,40)),white(Color(236,244,255));
 float pulse=reduced?0:clamp(meter.level,0.f,1.f);
 Pen glow(Color(80+int(pulse*130),127,248,215),1.4f);
 if(listening){float pad=5-2*pulse;g.DrawEllipse(&glow,pad,pad,52-2*pad,52-2*pad);}
 if(listening){
 g.FillEllipse(&accent,8,8,36,36);
 Pen mic(Color(12,38,44),1.7f);
 g.FillEllipse(&dark,23,16,6,12);g.DrawArc(&mic,19,19,14,13,0,180);
 g.DrawLine(&mic,26,32,26,36);g.DrawLine(&mic,22,36,30,36);
 }
 float phase=reduced?0:float(GetTickCount()%97400)/145.f;
 Pen wave(mint,2.8f);wave.SetLineCap(LineCapRound,LineCapRound,DashCapFlat);
 for(int i=0;i<13;i++){
 float energy=dockBusy?.65f:pulse;
 float extent=1+energy*(3+8*abs(sin(i*.83f+phase)));
 float center=(listening||dockWatch)?18.f:26.f;
 g.DrawLine(&wave,54.f+i*4.6f,center-extent,54.f+i*4.6f,center+extent);
 }
 if(dockWatch||listening){
 const wchar_t* label=dockRead?L"READ":dockTalk?L"TALK":dockLive?L"LIVE":dockWatch?L"WATCH":
  dockBusy?L"WORKING":dockStatus==L"STARTING MICROPHONE"?L"STARTING":
  dockMessage==L"Say that again"?L"REPEAT":dockMessage==L"Check microphone in Tools"?L"TEST MIC":
  dockStatus==L"STANDBY"?L"STANDBY":dockStatus==L"RECOGNIZING"?L"HEARD":L"LISTENING";
 SolidBrush tag(dockLive?Color(255,202,125):mint);
 FontFamily segoe(L"Segoe UI");Font small(&segoe,9,FontStyleBold,UnitPixel);
 StringFormat center;center.SetAlignment(StringAlignmentCenter);
 g.DrawString(label,-1,&small,PointF(82,29),&center,&tag);
 }
 if(listening||dockBusy||dockWatch){
  SolidBrush stopBg(Color(71,41,49)),stopInk(Color(255,227,227));
  g.FillEllipse(&stopBg,120,6,54,40);
  g.FillRectangle(&stopInk,143,14,8,8);
  FontFamily segoe(L"Segoe UI");Font stopText(&segoe,9,FontStyleBold,UnitPixel);
  StringFormat centered;centered.SetAlignment(StringAlignmentCenter);
  g.DrawString(L"STOP",-1,&stopText,PointF(147,25),&centered,&stopInk);
 }else{
  Pen arrow(Color(215,229,248),2.f);
  g.DrawLine(&arrow,141,28,147,22);g.DrawLine(&arrow,147,22,153,28);
 }
 }
 if(!listening){
  int size=max(1,36*height/dockHeight);
  if(auto icon=wingIcon(size))DrawIconEx(mem,8*w/dockWidth,8*height/dockHeight,icon,size,size,0,nullptr,DI_NORMAL);
 }
 BitBlt(screen,0,0,w,height,mem,0,0,SRCCOPY);
 SelectObject(mem,old);DeleteObject(bmp);DeleteDC(mem);EndPaint(h,&ps);
}
LRESULT CALLBACK dockProc(HWND h,UINT msg,WPARAM wp,LPARAM lp){
 switch(msg){
 case WM_MOUSEACTIVATE:return MA_NOACTIVATE;
 case WM_ERASEBKGND:return 1;
 case WM_PAINT:paintDock(h);return 0;
 case WM_RBUTTONUP:dockMenu();return 0;
 case WM_LBUTTONDOWN:{
 RECT r;GetClientRect(h,&r);int x=LOWORD(lp)*dockWidth/max(1L,r.right);
 if(x<50)event("dockMic");
 else if(x>=116&&(listening||dockBusy||dockWatch)){
  // Revoke on the native side before waiting for the WebView to repaint.
  ++micEpoch;listening=false;meter={};halt();InvalidateRect(dock,nullptr,FALSE);event("stop");
 }
 else if(x>=116){SetForegroundWindow(bar);event("focus");}
 else if(dockWatch&&HIWORD(lp)*dockHeight/max(1L,r.bottom)>25)event("endSession");
 else{ReleaseCapture();PostMessage(bar,WM_NCLBUTTONDOWN,HTCAPTION,0);}
 return 0;}
 }
 return DefWindowProc(h,msg,wp,lp);
}
void createDock(HINSTANCE inst){
 WNDCLASS wc{};wc.lpfnWndProc=dockProc;wc.hInstance=inst;wc.lpszClassName=L"GlideCueBar";wc.hCursor=LoadCursor(nullptr,IDC_HAND);RegisterClass(&wc);
 dock=CreateWindowEx(WS_EX_NOACTIVATE|WS_EX_TOOLWINDOW|WS_EX_TOPMOST,wc.lpszClassName,L"SkyGlide voice bar",WS_POPUP,0,0,dockWidth,dockHeight,bar,nullptr,inst,nullptr);
 registerTray();
}
