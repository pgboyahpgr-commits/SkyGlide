.class public Ldev/glidecue/Cue;
.super Landroid/accessibilityservice/AccessibilityService;
.implements Landroid/view/View$OnClickListener;
.implements Ljava/lang/Runnable;
.field public static service:Ldev/glidecue/Cue;
.field private bubble:Landroid/widget/ImageView;
.field private manager:Landroid/view/WindowManager;
.field public action:Ljava/lang/String;
.field public target:Ljava/lang/String;
.field private found:Landroid/view/accessibility/AccessibilityNodeInfo;
.field private matches:I
.field private budget:I

.method public constructor <init>()V
 .locals 0
 invoke-direct {p0},Landroid/accessibilityservice/AccessibilityService;-><init>()V
 return-void
.end method
.method public onAccessibilityEvent(Landroid/view/accessibility/AccessibilityEvent;)V
 .locals 0
 return-void
.end method
.method public onInterrupt()V
 .locals 1
 const/4 v0,0
 iput-object v0,p0,Ldev/glidecue/Cue;->action:Ljava/lang/String;
 return-void
.end method
.method protected onServiceConnected()V
 .locals 7
 invoke-super {p0},Landroid/accessibilityservice/AccessibilityService;->onServiceConnected()V
 sput-object p0,Ldev/glidecue/Cue;->service:Ldev/glidecue/Cue;
 iget-object v0,p0,Ldev/glidecue/Cue;->bubble:Landroid/widget/ImageView;
 if-nez v0,:done
 new-instance v0,Landroid/widget/ImageView;
 invoke-direct {v0,p0},Landroid/widget/ImageView;-><init>(Landroid/content/Context;)V
 iput-object v0,p0,Ldev/glidecue/Cue;->bubble:Landroid/widget/ImageView;
 const v1,@drawable/icon
 invoke-virtual {v0,v1},Landroid/widget/ImageView;->setImageResource(I)V
 const-string v1,"Speak to GlideCue"
 invoke-virtual {v0,v1},Landroid/view/View;->setContentDescription(Ljava/lang/CharSequence;)V
 invoke-virtual {v0,p0},Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
 const-string v1,"window"
 invoke-virtual {p0,v1},Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
 move-result-object v1
 check-cast v1,Landroid/view/WindowManager;
 iput-object v1,p0,Ldev/glidecue/Cue;->manager:Landroid/view/WindowManager;
 new-instance v1,Landroid/view/WindowManager$LayoutParams;
 const/4 v2,-2
 const/4 v3,-2
 const/16 v4,0x7f0
 const/16 v5,0x28
 const/4 v6,-3
 invoke-direct/range {v1 .. v6},Landroid/view/WindowManager$LayoutParams;-><init>(IIIII)V
 const/16 v2,0x15
 iput v2,v1,Landroid/view/WindowManager$LayoutParams;->gravity:I
 const/16 v2,0x12
 iput v2,v1,Landroid/view/WindowManager$LayoutParams;->x:I
 iget-object v2,p0,Ldev/glidecue/Cue;->manager:Landroid/view/WindowManager;
 invoke-interface {v2,v0,v1},Landroid/view/ViewManager;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
 :done
 return-void
.end method
.method public onDestroy()V
 .locals 2
 const/4 v0,0
 sput-object v0,Ldev/glidecue/Cue;->service:Ldev/glidecue/Cue;
 iget-object v0,p0,Ldev/glidecue/Cue;->bubble:Landroid/widget/ImageView;
 if-eqz v0,:end
 iget-object v1,p0,Ldev/glidecue/Cue;->manager:Landroid/view/WindowManager;
 invoke-interface {v1,v0},Landroid/view/ViewManager;->removeView(Landroid/view/View;)V
 :end
 invoke-super {p0},Landroid/accessibilityservice/AccessibilityService;->onDestroy()V
 return-void
.end method
.method public onClick(Landroid/view/View;)V
 .locals 4
 invoke-virtual {p0},Landroid/accessibilityservice/AccessibilityService;->getRootInActiveWindow()Landroid/view/accessibility/AccessibilityNodeInfo;
 move-result-object v0
 if-eqz v0,:skip
 invoke-virtual {v0},Landroid/view/accessibility/AccessibilityNodeInfo;->getPackageName()Ljava/lang/CharSequence;
 move-result-object v0
 if-eqz v0,:skip
 invoke-virtual {v0},Ljava/lang/Object;->toString()Ljava/lang/String;
 move-result-object v0
 const-string v1,"dev.glidecue"
 invoke-virtual {v1,v0},Ljava/lang/String;->equals(Ljava/lang/Object;)Z
 move-result v1
 if-nez v1,:skip
 new-instance v1,Landroid/content/Intent;
 const-class v2,Ldev/glidecue/Request;
 invoke-direct {v1,p0,v2},Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V
 const v2,0x10000000
 invoke-virtual {v1,v2},Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;
 const-string v2,"target"
 invoke-virtual {v1,v2,v0},Landroid/content/Intent;->putExtra(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
 invoke-virtual {p0,v1},Landroid/content/Context;->startActivity(Landroid/content/Intent;)V
 return-void
 :skip
 const-string v0,"Open the app you want to control first."
 invoke-direct {p0,v0},Ldev/glidecue/Cue;->toast(Ljava/lang/String;)V
 return-void
.end method
.method private toast(Ljava/lang/String;)V
 .locals 1
 const/4 v0,0
 invoke-static {p0,p1,v0},Landroid/widget/Toast;->makeText(Landroid/content/Context;Ljava/lang/CharSequence;I)Landroid/widget/Toast;
 move-result-object v0
 invoke-virtual {v0},Landroid/widget/Toast;->show()V
 return-void
.end method
# Visit only the active tree and ignore protected nodes. A null label selects scroll containers.
.method private visit(Landroid/view/accessibility/AccessibilityNodeInfo;Ljava/lang/String;I)V
 .locals 4
 if-eqz p1,:end
 if-lez p3,:end
 iget v0,p0,Ldev/glidecue/Cue;->budget:I
 if-lez v0,:end
 add-int/lit8 v0,v0,-1
 iput v0,p0,Ldev/glidecue/Cue;->budget:I
 invoke-virtual {p1},Landroid/view/accessibility/AccessibilityNodeInfo;->isPassword()Z
 move-result v0
 if-nez v0,:end
 invoke-virtual {p1},Landroid/view/accessibility/AccessibilityNodeInfo;->isVisibleToUser()Z
 move-result v0
 if-eqz v0,:children
 if-nez p2,:label
 invoke-virtual {p1},Landroid/view/accessibility/AccessibilityNodeInfo;->isScrollable()Z
 move-result v0
 if-eqz v0,:children
 goto :record
 :label
 invoke-virtual {p1},Landroid/view/accessibility/AccessibilityNodeInfo;->getText()Ljava/lang/CharSequence;
 move-result-object v0
 if-nez v0,:compare
 invoke-virtual {p1},Landroid/view/accessibility/AccessibilityNodeInfo;->getContentDescription()Ljava/lang/CharSequence;
 move-result-object v0
 if-eqz v0,:children
 :compare
 invoke-virtual {v0},Ljava/lang/Object;->toString()Ljava/lang/String;
 move-result-object v0
 invoke-virtual {p2,v0},Ljava/lang/String;->equalsIgnoreCase(Ljava/lang/String;)Z
 move-result v0
 if-eqz v0,:children
 :record
 iput-object p1,p0,Ldev/glidecue/Cue;->found:Landroid/view/accessibility/AccessibilityNodeInfo;
 iget v0,p0,Ldev/glidecue/Cue;->matches:I
 add-int/lit8 v0,v0,1
 iput v0,p0,Ldev/glidecue/Cue;->matches:I
 :children
 invoke-virtual {p1},Landroid/view/accessibility/AccessibilityNodeInfo;->getChildCount()I
 move-result v0
 const/4 v1,0
 add-int/lit8 p3,p3,-1
 :loop
 if-ge v1,v0,:end
 iget v2,p0,Ldev/glidecue/Cue;->budget:I
 if-lez v2,:end
 invoke-virtual {p1,v1},Landroid/view/accessibility/AccessibilityNodeInfo;->getChild(I)Landroid/view/accessibility/AccessibilityNodeInfo;
 move-result-object v2
 invoke-direct {p0,v2,p2,p3},Ldev/glidecue/Cue;->visit(Landroid/view/accessibility/AccessibilityNodeInfo;Ljava/lang/String;I)V
 add-int/lit8 v1,v1,1
 goto :loop
 :end
 return-void
.end method
.method public run()V
 .locals 7
 sget-object v0,Ldev/glidecue/Cue;->service:Ldev/glidecue/Cue;
 if-ne v0,p0,:end
 iget-object v0,p0,Ldev/glidecue/Cue;->action:Ljava/lang/String;
 if-eqz v0,:end
 const/4 v1,0
 iput-object v1,p0,Ldev/glidecue/Cue;->action:Ljava/lang/String;
 invoke-virtual {p0},Landroid/accessibilityservice/AccessibilityService;->getRootInActiveWindow()Landroid/view/accessibility/AccessibilityNodeInfo;
 move-result-object v1
 if-eqz v1,:changed
 invoke-virtual {v1},Landroid/view/accessibility/AccessibilityNodeInfo;->getPackageName()Ljava/lang/CharSequence;
 move-result-object v2
 if-eqz v2,:changed
 invoke-virtual {v2},Ljava/lang/Object;->toString()Ljava/lang/String;
 move-result-object v2
 iget-object v3,p0,Ldev/glidecue/Cue;->target:Ljava/lang/String;
 invoke-virtual {v2,v3},Ljava/lang/String;->equals(Ljava/lang/Object;)Z
 move-result v2
 if-eqz v2,:changed
 const-string v2,"(go )?back"
 const/4 v3,1
 invoke-virtual {v0,v2},Ljava/lang/String;->matches(Ljava/lang/String;)Z
 move-result v4
 if-nez v4,:global
 const-string v2,"(go )?home"
 const/4 v3,2
 invoke-virtual {v0,v2},Ljava/lang/String;->matches(Ljava/lang/String;)Z
 move-result v4
 if-nez v4,:global
 const-string v2,"recent apps"
 const/4 v3,3
 invoke-virtual {v0,v2},Ljava/lang/String;->equals(Ljava/lang/Object;)Z
 move-result v4
 if-nez v4,:global
 const-string v2,"(show )?notifications"
 const/4 v3,4
 invoke-virtual {v0,v2},Ljava/lang/String;->matches(Ljava/lang/String;)Z
 move-result v4
 if-nez v4,:global
 const/4 v2,0
 const-string v4,"scroll down"
 const/16 v3,0x1000
 invoke-virtual {v0,v4},Ljava/lang/String;->equals(Ljava/lang/Object;)Z
 move-result v4
 if-nez v4,:search
 const-string v4,"scroll up"
 const/16 v3,0x2000
 invoke-virtual {v0,v4},Ljava/lang/String;->equals(Ljava/lang/Object;)Z
 move-result v4
 if-nez v4,:search
 const-string v4,"(tap|click) .+"
 invoke-virtual {v0,v4},Ljava/lang/String;->matches(Ljava/lang/String;)Z
 move-result v4
 if-eqz v4,:unsupported
 const-string v4,"^(tap|click) "
 const-string v5,""
 invoke-virtual {v0,v4,v5},Ljava/lang/String;->replaceFirst(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
 move-result-object v2
 const/16 v3,0x10
 :search
 const/4 v4,0
 iput v4,p0,Ldev/glidecue/Cue;->matches:I
 const/16 v4,0x190
 iput v4,p0,Ldev/glidecue/Cue;->budget:I
 const/16 v4,0x20
 invoke-direct {p0,v1,v2,v4},Ldev/glidecue/Cue;->visit(Landroid/view/accessibility/AccessibilityNodeInfo;Ljava/lang/String;I)V
 iget-object v4,p0,Ldev/glidecue/Cue;->found:Landroid/view/accessibility/AccessibilityNodeInfo;
 const/4 v5,0
 iput-object v5,p0,Ldev/glidecue/Cue;->found:Landroid/view/accessibility/AccessibilityNodeInfo;
 iget v5,p0,Ldev/glidecue/Cue;->matches:I
 const/4 v6,1
 if-ne v5,v6,:miss
 iget v5,p0,Ldev/glidecue/Cue;->budget:I
 if-lez v5,:miss
 if-eqz v2,:act
 const/4 v6,4
 :parent
 if-eqz v4,:miss
 if-eqz v6,:miss
 invoke-virtual {v4},Landroid/view/accessibility/AccessibilityNodeInfo;->isClickable()Z
 move-result v5
 if-nez v5,:act
 invoke-virtual {v4},Landroid/view/accessibility/AccessibilityNodeInfo;->getParent()Landroid/view/accessibility/AccessibilityNodeInfo;
 move-result-object v4
 add-int/lit8 v6,v6,-1
 goto :parent
 :act
 invoke-virtual {v4,v3},Landroid/view/accessibility/AccessibilityNodeInfo;->performAction(I)Z
 move-result v5
 if-eqz v5,:miss
 return-void
 :global
 invoke-virtual {p0,v3},Landroid/accessibilityservice/AccessibilityService;->performGlobalAction(I)Z
 move-result v5
 if-nez v5,:end
 :miss
 const-string v0,"No unique available control. Try another label."
 goto :notice
 :changed
 const-string v0,"App changed. Nothing was done."
 goto :notice
 :unsupported
 const-string v0,"Try Tap Search, Scroll down or Go home."
 :notice
 invoke-direct {p0,v0},Ldev/glidecue/Cue;->toast(Ljava/lang/String;)V
 :end
 return-void
.end method
