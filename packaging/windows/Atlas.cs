using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
[assembly:System.Reflection.AssemblyVersion("0.1.0.0")]
[assembly:System.Reflection.AssemblyProduct("ShoreSense")]
class Atlas {
 const string root=@"D:\Chatgpt projects\CoastVision-AI";
 static void Check(string p) {
  if(!Path.GetFullPath(p).StartsWith(root+@"\",StringComparison.OrdinalIgnoreCase)) throw new IOException();
  while(p!=null){
   if((File.Exists(p)||Directory.Exists(p)) && (File.GetAttributes(p)&FileAttributes.ReparsePoint)!=0) throw new IOException();
   p=Path.GetDirectoryName(p);
  }
 }
 [STAThread] static int Main(string[] args){
  bool test=args.Length==1 && args[0]=="--capture";
  try {
   string dir=AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\');
   Check(dir);
   string py=dir+@"\runtime\pythonw.exe";
   Check(py);
   string script=dir+@"\runtime\desktop.py";
   Check(script);
   string run=File.ReadAllText(dir+@"\run.txt").Trim();
   if(!System.Text.RegularExpressions.Regex.IsMatch(run,"^[a-f0-9]{12}$")) throw new IOException();
   var p=new ProcessStartInfo(py,"-B \""+script+"\" "+run+(test?" --capture":""));
   p.UseShellExecute=false;p.WorkingDirectory=root;
   foreach(string k in "TEMP TMP TMPDIR USERPROFILE HOME LOCALAPPDATA APPDATA XDG_CACHE_HOME XDG_CONFIG_HOME QT_CACHE_DIR QT_PROFILE_DIR".Split(' ')){
    string path=root+@"\.local\"+(k.StartsWith("T")?"temp":@"cache\"+k);
    Check(path);p.EnvironmentVariables[k]=path;
   }
   if(test)p.EnvironmentVariables["QT_QPA_PLATFORM"]="offscreen";
   using(var child=Process.Start(p)){
    child.WaitForExit();
    if(child.ExitCode!=0 && !test)MessageBox.Show("Check that the project run is intact and close any other viewer window.","ShoreSense");
    return child.ExitCode;
   }
  }catch(Exception){if(!test)MessageBox.Show("Open the complete preview folder inside the D: project.","ShoreSense");return 1;}
 }
}
