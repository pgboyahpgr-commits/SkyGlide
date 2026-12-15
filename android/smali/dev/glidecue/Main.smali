.class public Ldev/glidecue/Main;
.super Landroid/app/Activity;

.method public constructor <init>()V
 .locals 0
 invoke-direct {p0}, Landroid/app/Activity;-><init>()V
 return-void
.end method
.method public onCreate(Landroid/os/Bundle;)V
 .locals 1
 invoke-super {p0,p1}, Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V
 const v0, @layout/main
 invoke-virtual {p0,v0}, Landroid/app/Activity;->setContentView(I)V
 return-void
.end method
.method public settings(Landroid/view/View;)V
 .locals 2
 new-instance v0,Landroid/content/Intent;
 const-string v1,"android.settings.ACCESSIBILITY_SETTINGS"
 invoke-direct {v0,v1},Landroid/content/Intent;-><init>(Ljava/lang/String;)V
 invoke-virtual {p0,v0},Landroid/app/Activity;->startActivity(Landroid/content/Intent;)V
 return-void
.end method
