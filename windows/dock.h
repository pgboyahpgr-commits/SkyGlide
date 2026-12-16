// The compact controller is drawn by Win32, including its live microphone meter.
HWND dock;
bool compactNative=false,dockBusy=false;
wstring dockStatus=L"SkyGlide",dockMessage=L"Click the mic to begin";
int dockLevel=0;
DWORD lastLevel=0;
float shownLevel=0;
bool meterRunning=false;
void startMeter(){
 if(!meterRunning && !reduced && compactNative && (dockBusy || dockLevel)){
   meterRunning=SetTimer(bar,5,16,nullptr)!=0;
 }
}
void meterFrame(){
 float goal=GetTickCount()-lastLevel<145?float(dockLevel):0.f;
 shownLevel+=(goal-shownLevel)*(goal>shownLevel?.46f:.19f);
 if(!compactNative||reduced||(!dockBusy&&!goal&&shownLevel<.6f)){
   shownLevel=0;dockLevel=0;KillTimer(bar,5);meterRunning=false;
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
HICON flightIcon(){
 using namespace Gdiplus;
 Bitmap icon(64,64,PixelFormat32bppARGB);
 {
 Graphics g(&icon);g.SetSmoothingMode(SmoothingModeAntiAlias);
 g.Clear(Color(0,0,0,0));SolidBrush ink(Color(19,27,44)),mint(Color(117,242,211)),blue(Color(156,191,255));
 g.FillEllipse(&ink,0,0,64,64);
 Point wing[]={{9,27},{54,12},{33,33},{20,33}};
 Point tail[]={{23,38},{36,38},{54,12},{36,52}};
 g.FillPolygon(&mint,wing,4);g.FillPolygon(&blue,tail,4);
 }
 HICON result=nullptr;icon.GetHICON(&result);
 return result?result:LoadIcon(nullptr,IDI_APPLICATION);
}
void registerTray(){
 static HICON symbol=flightIcon();
 SendMessage(bar,WM_SETICON,ICON_SMALL,(LPARAM)symbol);
 SendMessage(bar,WM_SETICON,ICON_BIG,(LPARAM)symbol);
 tray.cbSize=sizeof tray;tray.hWnd=bar;tray.uID=11;tray.uFlags=NIF_ICON|NIF_TIP|NIF_MESSAGE;
 tray.uCallbackMessage=WM_APP+44;tray.hIcon=symbol;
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
 g.ScaleTransform(w/410.f,height/66.f);
 Color mint=listening?Color(135,247,216):Color(179,201,255);
 LinearGradientBrush bg(Point(0,0),Point(410,66),Color(27,45,61),Color(12,16,26));g.FillRectangle(&bg,0,0,410,66);
 SolidBrush accent(mint),textColor(Color(248,250,255)),dark(Color(14,27,40)),ghost(Color(40,50,63));
 if(listening&&!reduced){
 int energy=int(shownLevel);
 Pen rim(Color(80+energy,126,245,212),1.5f);
 float pad=7-energy*.026f;g.DrawEllipse(&rim,pad,pad,66-2*pad,66-2*pad);
 }
 g.FillEllipse(&accent,10,10,46,46);
 Pen icon(Color(14,27,40),2.f);g.FillEllipse(&dark,29,22,8,14);g.DrawArc(&icon,25,25,16,15,0,180);g.DrawLine(&icon,33,40,33,44);g.DrawLine(&icon,29,44,37,44);
 FontFamily segoe(L"Segoe UI");Font small(&segoe,11,FontStyleBold,UnitPixel),body(&segoe,15,FontStyleRegular,UnitPixel);
 StringFormat fmt;fmt.SetFormatFlags(StringFormatFlagsNoWrap);fmt.SetTrimming(StringTrimmingEllipsisCharacter);
 g.DrawString(dockStatus.c_str(),-1,&small,RectF(68,13,207,18),&fmt,&accent);
 g.DrawString(dockMessage.c_str(),-1,&body,RectF(67,29,208,25),&fmt,&textColor);
 int level=int(shownLevel);
 for(int i=0;i<13;i++){
   float phase=reduced?0:float(GetTickCount()%97400)/155.f;
   float amount=dockBusy?0.85f:min(1.f,level/70.f);
   float size=3+amount*(6+16*abs(sin(i*1.31f+phase)));
   Pen wave(mint,2.7f);wave.SetLineCap(LineCapRound,LineCapRound,DashCapFlat);
   g.DrawLine(&wave,278.f+i*4.6f,33.f-size/2,278.f+i*4.6f,33.f+size/2);
 }
 g.FillEllipse(&ghost,342,18,30,30);g.FillRectangle(&textColor,352,28,10,10);
 Pen arrow(Color(210,223,239),2.f);g.DrawLine(&arrow,382,36,388,30);g.DrawLine(&arrow,388,30,394,36);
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
 RECT r;GetClientRect(h,&r);int x=LOWORD(lp)*410/max(1L,r.right);
 if(x<62)event("dockMic");
 else if(x>=375){SetForegroundWindow(bar);event("focus");}
 else if(x>=338){halt();event("stop");}
 else{ReleaseCapture();PostMessage(bar,WM_NCLBUTTONDOWN,HTCAPTION,0);}
 return 0;}
 }
 return DefWindowProc(h,msg,wp,lp);
}
void createDock(HINSTANCE inst){
 WNDCLASS wc{};wc.lpfnWndProc=dockProc;wc.hInstance=inst;wc.lpszClassName=L"GlideCueBar";wc.hCursor=LoadCursor(nullptr,IDC_HAND);RegisterClass(&wc);
 dock=CreateWindowEx(WS_EX_NOACTIVATE|WS_EX_TOOLWINDOW|WS_EX_TOPMOST,wc.lpszClassName,L"SkyGlide voice bar",WS_POPUP,0,0,410,66,bar,nullptr,inst,nullptr);
 registerTray();
}
