// Included inside Ink. All poses are painted in a 56-unit square. Cache the
// surface between expression changes so moving a face only moves its HWND.
string avatar="plane",painted;
enum Pose { Awake, Blink, Rest, Draw, Smile, Thinking };
Pose lastPose=Awake;
DWORD celebrate=0;
void character(Graphics& g,Pose pose){
 SolidBrush ink(Color(18,31,53)),snow(Color(239,248,255)),mint(Color(125,255,231)),
  amber(Color(255,144,66)),lilac(Color(178,159,255)),blue(Color(68,143,252));
 Pen edge(Color(20,34,57),2.f),light(Color(140,255,236),1.7f);
 edge.SetLineJoin(LineJoinRound);
 g.TranslateTransform(40.f,28.f);
 if(avatar=="orb"){
  for(int i=15;i>=10;--i){
   SolidBrush glow(Color(40+i,60,215,242));g.FillEllipse(&glow,-i,-i,2*i,2*i);
  }
  g.FillEllipse(&ink,-10,-10,20,20);
  g.DrawArc(&light,-12,-12,24,24,207,68);
 }else if(avatar=="robot"||avatar=="astronaut"){
  bool bot=avatar=="robot";
  if(bot){
   g.DrawLine(&edge,0,-7,0,-14);g.FillEllipse(&mint,-2,-16,4,4);
   g.FillRectangle(&blue,-14,-4,28,9);
   g.FillRectangle(&snow,-11,-9,22,19);g.DrawRectangle(&edge,-11,-9,22,19);
  }else{
   g.FillEllipse(&snow,-13,-14,26,28);g.DrawEllipse(&edge,-13,-14,26,28);
   g.FillRectangle(&blue,-14,-3,3,7);g.FillRectangle(&blue,11,-3,3,7);
  }
  g.FillEllipse(&ink,-10,-7,20,15);
  g.FillEllipse(&blue,-4,8,8,2);
 }else{
  auto coat=avatar=="fox"?&amber:&lilac;
  PointF ears[]={{-12,-13},{-5,-8},{5,-8},{12,-13},{11,0},{0,10},{-11,0}};
  g.DrawPolygon(&edge,ears,7);g.FillPolygon(coat,ears,7);
  g.FillEllipse(coat,-12,-8,24,20);
  PointF muzzle[]={{-12,2},{0,5},{12,2},{0,13}};
  if(avatar=="fox")g.FillPolygon(&snow,muzzle,4);
  else {g.FillEllipse(&snow,-6,3,12,7);g.DrawLine(&edge,-14,3,-9,4);g.DrawLine(&edge,14,3,9,4);}
  g.FillEllipse(&ink,-2,4,4,3);
 }
 bool pet=avatar=="cat"||avatar=="fox";
 auto pen=pet?&edge:&light;
 for(int x:{-4,4}){
  if(pose==Rest||pose==Blink)g.DrawLine(pen,x-2,1,x+2,1);
  else if(pose==Smile)g.DrawArc(pen,x-2,-2,4,5,185,170);
  else g.FillEllipse(pet?&ink:&mint,x-1+(pose==Draw),pose==Thinking?-4:-2,3,5);
 }
 if(pose==Rest)g.DrawArc(pen,-2,2,4,2,0,180);
 if(pose==Smile||pose==Draw)g.FillEllipse(&mint,-13,-16,4,4);
}
