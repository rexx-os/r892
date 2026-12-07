# --- Hari Jadhav R8 Tool : default ProGuard rules ---
-keepattributes *Annotation*, Signature, InnerClasses, EnclosingMethod
-dontwarn **

# Android entry points
-keep class * extends android.app.Activity
-keep class * extends android.app.Service
-keep class * extends android.app.Application
-keep class * extends android.content.BroadcastReceiver
-keep class * extends android.content.ContentProvider
-keep class * extends android.app.backup.BackupAgentHelper

# XML se inflate hone wali views
-keep public class * extends android.view.View {
    public <init>(android.content.Context);
    public <init>(android.content.Context, android.util.AttributeSet);
    public <init>(android.content.Context, android.util.AttributeSet, int);
}

# Apne model/reflection classes yahan daalo
# -keep class com.example.model.** { *; }
