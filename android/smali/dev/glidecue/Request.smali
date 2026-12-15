.class public Ldev/glidecue/Request;
.super Landroid/app/Activity;
.field private command:Landroid/widget/EditText;

.method public constructor <init>()V
 .locals 0
 invoke-direct {p0},Landroid/app/Activity;-><init>()V
 return-void
.end method

.method public onCreate(Landroid/os/Bundle;)V
 .locals 3
 invoke-super {p0,p1},Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V
 const v0,@layout/request
 invoke-virtual {p0,v0},Landroid/app/Activity;->setContentView(I)V
 const v0,@id/command
 invoke-virtual {p0,v0},Landroid/app/Activity;->findViewById(I)Landroid/view/View;
 move-result-object v0
 check-cast v0,Landroid/widget/EditText;
 iput-object v0,p0,Ldev/glidecue/Request;->command:Landroid/widget/EditText;
 if-nez p1,:done
 new-instance v0,Landroid/content/Intent;
 const-string v1,"android.speech.action.RECOGNIZE_SPEECH"
 invoke-direct {v0,v1},Landroid/content/Intent;-><init>(Ljava/lang/String;)V
 const-string v1,"android.speech.extra.LANGUAGE_MODEL"
 const-string v2,"free_form"
 invoke-virtual {v0,v1,v2},Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
 const-string v1,"android.speech.extra.PROMPT"
 const-string v2,"GlideCue • Say a command"
 invoke-virtual {v0,v1,v2},Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
 const/4 v1,0x1
 :start
 invoke-virtual {p0,v0,v1},Landroid/app/Activity;->startActivityForResult(Landroid/content/Intent;I)V
 :end
 .catch Landroid/content/ActivityNotFoundException; {:start .. :end} :fallback
 goto :done
 :fallback
 move-exception v0
 :done
 return-void
.end method

.method protected onActivityResult(IILandroid/content/Intent;)V
 .locals 2
 invoke-super {p0,p1,p2,p3},Landroid/app/Activity;->onActivityResult(IILandroid/content/Intent;)V
 const/4 v0,-0x1
 if-ne p2,v0,:done
 if-eqz p3,:done
 const-string v0,"android.speech.extra.RESULTS"
 invoke-virtual {p3,v0},Landroid/content/Intent;->getStringArrayListExtra(Ljava/lang/String;)Ljava/util/ArrayList;
 move-result-object v0
 if-eqz v0,:done
 invoke-virtual {v0},Ljava/util/ArrayList;->size()I
 move-result v1
 if-eqz v1,:done
 const/4 v1,0
 invoke-virtual {v0,v1},Ljava/util/ArrayList;->get(I)Ljava/lang/Object;
 move-result-object v0
 check-cast v0,Ljava/lang/String;
 iget-object v1,p0,Ldev/glidecue/Request;->command:Landroid/widget/EditText;
 invoke-virtual {v1,v0},Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
 :done
 return-void
.end method
.method public cancel(Landroid/view/View;)V
 .locals 0
 invoke-virtual {p0},Landroid/app/Activity;->finish()V
 return-void
.end method
.method public approve(Landroid/view/View;)V
 .locals 5
 iget-object v0,p0,Ldev/glidecue/Request;->command:Landroid/widget/EditText;
 invoke-virtual {v0},Landroid/widget/EditText;->getText()Landroid/text/Editable;
 move-result-object v0
 invoke-virtual {v0},Ljava/lang/Object;->toString()Ljava/lang/String;
 move-result-object v0
 invoke-virtual {v0},Ljava/lang/String;->trim()Ljava/lang/String;
 move-result-object v0
 sget-object v1,Ljava/util/Locale;->ROOT:Ljava/util/Locale;
 invoke-virtual {v0,v1},Ljava/lang/String;->toLowerCase(Ljava/util/Locale;)Ljava/lang/String;
 move-result-object v0
 invoke-virtual {p0},Landroid/app/Activity;->finish()V
 sget-object v1,Ldev/glidecue/Cue;->service:Ldev/glidecue/Cue;
 if-eqz v1,:done
 invoke-virtual {p0},Landroid/app/Activity;->getIntent()Landroid/content/Intent;
 move-result-object v2
 const-string v3,"target"
 invoke-virtual {v2,v3},Landroid/content/Intent;->getStringExtra(Ljava/lang/String;)Ljava/lang/String;
 move-result-object v2
 iput-object v2,v1,Ldev/glidecue/Cue;->target:Ljava/lang/String;
 iput-object v0,v1,Ldev/glidecue/Cue;->action:Ljava/lang/String;
 new-instance v2,Landroid/os/Handler;
 invoke-direct {v2},Landroid/os/Handler;-><init>()V
 const-wide/16 v3,0x2bc
 invoke-virtual {v2,v1,v3,v4},Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
 :done
 return-void
.end method
