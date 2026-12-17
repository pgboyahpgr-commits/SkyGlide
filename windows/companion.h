// Joyride's pearl cursor, adapted from docs/icon.svg (MIT, see NOTICE.txt).
// Origin is the pointing tip. Preserve callers' DPI and motion transforms.
void drawJoy(Gdiplus::Graphics& g,float x,float y,float size,bool closed=false,bool smile=false){
 using namespace Gdiplus;
 GraphicsState old=g.Save();
 g.TranslateTransform(x,y);
 g.ScaleTransform(size/24.f,size/24.f);
 g.SetSmoothingMode(SmoothingModeAntiAlias);
 GraphicsPath body;
 body.AddBezier(1.4f,5.5f,.7f,2.f,2.5f,.5f,5.4f,1.2f);
 body.AddBezier(5.4f,1.2f,10.f,2.3f,17.8f,5.2f,21.4f,7.1f);
 body.AddBezier(21.4f,7.1f,24.f,8.4f,24.3f,11.5f,21.4f,12.5f);
 body.AddLine(21.4f,12.5f,16.2f,14.f);
 body.AddBezier(16.2f,14.f,15.f,14.3f,14.4f,14.8f,13.9f,15.8f);
 body.AddLine(13.9f,15.8f,11.5f,21.1f);
 body.AddBezier(11.5f,21.1f,10.2f,23.8f,7.3f,24.1f,6.f,20.9f);
 body.AddBezier(6.f,20.9f,4.3f,16.8f,2.4f,10.2f,1.4f,5.5f);
 body.CloseFigure();
 LinearGradientBrush fill(PointF(6,3),PointF(14,22),Color(255,255,255),Color(165,181,231));
 Pen edge(Color(32,56,125),1.75f);
 g.DrawPath(&edge,&body);g.FillPath(&fill,&body);
 SolidBrush eye(Color(22,21,34));
 for(float cx:{7.3f,12.3f}){
  float ry=closed?.5f:1.9f;
  g.FillEllipse(&eye,cx-1.2f,10.f-ry,2.4f,2*ry);
 }
 if(smile){Pen mouth(Color(22,21,34),1.f);g.DrawArc(&mouth,8,11,4,3,15,150);}
 g.Restore(old);
}
