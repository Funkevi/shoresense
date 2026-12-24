using System;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Windows.Forms;
[assembly:System.Reflection.AssemblyVersion("0.1.0.0")]
[assembly:System.Reflection.AssemblyProduct("ShoreSense")]
class Setup {
 const string root=@"D:\Chatgpt projects\CoastVision-AI";
 const string title="ShoreSense | Research preview";
 [STAThread] static int Main(string[] args){
  bool test=args.Length==1 && args[0]=="--verify-install";
  int failure = 10;
  try {
   string parent=root+@"\dist\windows";
   if(!String.Equals(AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\'), parent, StringComparison.OrdinalIgnoreCase))throw new IOException();
   failure = 11;
   string zip=parent+@"\ShorelineChangeTracker-0.1.0.zip";
   for(string p=zip;p!=null;p=Path.GetDirectoryName(p))
     if((File.GetAttributes(p)&FileAttributes.ReparsePoint)!=0)throw new IOException();
   failure = 12;
   string output=root+@"\installed";
   if(Directory.Exists(output)||File.Exists(output)||new DriveInfo("D").AvailableFreeSpace<2000000000L)throw new IOException();
   if(!test && MessageBox.Show("Install the offline project viewer in the D: project's installed folder? Requires the original Duck run.",title,MessageBoxButtons.OKCancel)!=DialogResult.OK)return 2;
   failure = 13;
   using(var f=File.OpenRead(zip)){
    if(BitConverter.ToString(SHA256.Create().ComputeHash(f)).Replace("-","")!="ZIPHASH")throw new InvalidDataException();
    f.Position=0;
    failure = 14;
    using(var archive=new ZipArchive(f,ZipArchiveMode.Read)){
     var seen=new System.Collections.Generic.HashSet<string>(StringComparer.OrdinalIgnoreCase);
     long total=0;
     foreach(var e in archive.Entries){
      string path=e.FullName.Replace('/','\\');
      if(path.Contains(":")||path.StartsWith("\\")||path.Contains("..")||!seen.Add(path)||(total+=e.Length)>1600000000L)throw new InvalidDataException();
     }
     failure = 15;
     string stage=root+@"\.setup-"+Guid.NewGuid().ToString("N");
     Directory.CreateDirectory(stage);
     archive.ExtractToDirectory(stage);
     Directory.Move(stage,output);
    }
   }
   if(!test)MessageBox.Show("Open installed\\CoastVisionAI.exe in this project.",title);
   return 0;
  }catch(Exception e){if(!test)MessageBox.Show("Installation stopped. Keep the original ZIP beside Setup, verify space and check for an existing installation. "+e.GetType().Name,title);return test ? failure : 1;}
 }
}
