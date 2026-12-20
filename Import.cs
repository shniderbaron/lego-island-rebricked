using System;
using System.IO;
using System.Text;
using System.Collections.Generic;
using System.Reflection;
using System.Linq;

internal class GameData {
    public static readonly string Home=AppDomain.CurrentDomain.BaseDirectory;
    public static readonly string Content=Path.Combine(Home,"GameData");
    public static readonly string[] List=GetList();
    static string[] GetList(){
        using(var input=Assembly.GetExecutingAssembly().GetManifestResourceStream("Files.txt"))
        using(var r=new StreamReader(input))return r.ReadToEnd().Split(new[]{'\r','\n'},StringSplitOptions.RemoveEmptyEntries);
    }
    public static string[] Candidates(string name) {
        return new[]{name,"DATA/DISK/"+name,"CD/"+name,"CD/DATA/DISK/"+name,"GameData/"+name,"LEGO Island/"+name};
    }
    public static bool IsDisc(string path) {
        return Candidates("LEGO/Scripts/Isle/ISLE.SI").Any(s=>File.Exists(Path.Combine(path,s)));
    }
    public static string Disc(){
        foreach(var d in DriveInfo.GetDrives())try {
            if(d.DriveType==DriveType.CDRom && d.IsReady && IsDisc(d.RootDirectory.FullName))
                return d.RootDirectory.FullName;
        }catch(IOException){}catch(UnauthorizedAccessException){}
        return null;
    }
    public static string Check(string path) {
        long total=0;
        foreach(var name in List){
            string fn=Path.Combine(path,name);
            if(!File.Exists(fn))return "Missing "+name;
            using(var stream=File.OpenRead(fn)){
                if(stream.Length==0 && !name.EndsWith(".DTA",StringComparison.OrdinalIgnoreCase))return "Empty file "+name;
                total+=stream.Length;
                if(name.EndsWith(".SI",StringComparison.OrdinalIgnoreCase)){
                    byte[] hdr=Read(stream,0,12);
                    if(Encoding.ASCII.GetString(hdr,0,4)!="RIFF" || Encoding.ASCII.GetString(hdr,8,4)!="OMNI")
                        return "Unrecognized game stream in "+name;
                }
                if(name.EndsWith(".WDB",StringComparison.OrdinalIgnoreCase)){
                    int worlds=BitConverter.ToInt32(Read(stream,0,4),0);
                    if(worlds<1 || worlds>512 || stream.Length<10000)return "Invalid world database";
                }
            }
        }
        if(total<128*1024*1024)return "This copy appears to be incomplete.";
        return null;
    }
    class Part {
        public string Path;
        public long Size,Start;
        public Part(string file,long begin,long size){Path=file;Start=begin;Size=size;}
    }
    static byte[] Read(Stream s,long offset,int count) {
        byte[] data=new byte[count];
        s.Position=offset;
        for(int i=0;i<count;){
            int n=s.Read(data,i,count-i);
            if(n==0)throw new InvalidDataException("Unexpected end of disc data.");
            i+=n;
        }
        return data;
    }
    static readonly HashSet<string> wanted=new HashSet<string>(List.SelectMany(n=>Candidates(n)),StringComparer.OrdinalIgnoreCase);
    static void Index(Stream disc,Dictionary<string,Part> map){
        byte[] pvd=null;
        for(int sec=16;sec<48;sec++){
            var v=Read(disc,2048L*sec,2048);
            if(Encoding.ASCII.GetString(v,1,5)!="CD001") break;
            if(v[0]==1){pvd=v;break;}
            if(v[0]==255)break;
        }
        if(pvd==null || BitConverter.ToUInt16(pvd,128)!=2048)
            throw new InvalidDataException("Select a standard ISO 9660 image, or open the disc as a folder.");
        int reads=0;
        IndexFolder(disc,map,"",BitConverter.ToUInt32(pvd,158)*2048L,BitConverter.ToUInt32(pvd,166),ref reads);
    }
    static void IndexFolder(Stream disc,Dictionary<string,Part> map,string prefix,long start,long length,ref int reads){
        if(++reads>256 || length>4194304 || length<34 || start+length>disc.Length)
            throw new InvalidDataException("Invalid ISO directory.");
        byte[] block=Read(disc,start,(int)length);
        for(int i=0;i<length;){
            int size=block[i];
            if(size==0){i=(i/2048+1)*2048;continue;}
            if(size<34 || i+size>length || 33+block[i+32]>size)throw new InvalidDataException("Damaged disc record.");
            int count=block[i+32];
            if(count>1 || block[i+33]>1){
                string fname=Encoding.ASCII.GetString(block,i+33,count).Split(';')[0].TrimEnd('.');
                string name=prefix+fname;
                long pos=BitConverter.ToUInt32(block,i+2)*2048L, len=BitConverter.ToUInt32(block,i+10);
                if((block[i+25]&2)!=0){
                    string key=name+"/";
                    if(wanted.Any(n=>n.StartsWith(key,StringComparison.OrdinalIgnoreCase)))
                        IndexFolder(disc,map,key,pos,len,ref reads);
                }else if(wanted.Contains(name) && pos+len<=disc.Length)map[name]=new Part(null,pos,len);
            }
            i+=size;
        }
    }
    public static void Import(string source,Action<int,string> progress){
        if(Directory.Exists(Content))throw new IOException("The GameData folder already exists. Your files have been left intact.");
        source=Path.GetFullPath(source);
        bool image=File.Exists(source);
        var parts=new Dictionary<string,Part>(StringComparer.OrdinalIgnoreCase);
        using(FileStream disc=image?File.OpenRead(source):null){
            if(image)Index(disc,parts);
            else {
                if(new DirectoryInfo(source).Name.Equals("LEGO",StringComparison.OrdinalIgnoreCase))
                    source=Directory.GetParent(source).FullName;
                foreach(var name in wanted){
                    var path=Path.Combine(source,name);
                    if(File.Exists(path))parts[name]=new Part(path,0,new FileInfo(path).Length);
                }
            }
            long total=0,done=0;
            var tasks=new Dictionary<string,Part>();
            foreach(var name in List){
                var found=Candidates(name).FirstOrDefault(n=>parts.ContainsKey(n));
                if(found==null)throw new InvalidDataException("Could not find "+name+". Select the root of the full LEGO Island CD or its ISO.");
                var part=parts[found];
                total+=part.Size;
                if(total>1024L*1024*1024)throw new InvalidDataException("Unexpected data size.");
                tasks.Add(name,part);
            }
            if(total<128*1024*1024)throw new InvalidDataException("The disc data is incomplete.");
            string stage=Path.Combine(Home,"Import-"+Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(stage);
            byte[] buffer=new byte[1024*1024];
            try {
                foreach(var task in tasks.OrderBy(t=>t.Value.Start)){
                    var part=task.Value;
                    string target=Path.Combine(stage,task.Key);
                    Directory.CreateDirectory(Path.GetDirectoryName(target));
                    using(FileStream local=image?null:File.OpenRead(part.Path))
                    using(var output=new FileStream(target,FileMode.CreateNew,FileAccess.Write,FileShare.None)){
                        Stream input=disc??local;
                        input.Position=part.Start;
                        long remain=part.Size;
                        while(remain>0){
                            int n=input.Read(buffer,0,(int)Math.Min(remain,buffer.Length));
                            if(n<=0)throw new IOException("Could not read "+task.Key);
                            output.Write(buffer,0,n);remain-=n;done+=n;
                            progress((int)(done*99/total),Path.GetFileName(task.Key));
                        }
                    }
                }
                string error=Check(stage);
                if(error!=null)throw new InvalidDataException(error);
                Directory.Move(stage,Content);
                progress(100,"All 46 data files are ready.");
            }finally{
                // Only remove files created in this run, never touch the source or an existing install.
                if(Directory.Exists(stage) && Path.GetDirectoryName(Path.GetFullPath(stage)).TrimEnd('\\')==Home.TrimEnd('\\')){
                    foreach(var name in List){
                        string f=Path.Combine(stage,name);
                        if(File.Exists(f))File.Delete(f);
                    }
                    foreach(var dir in Directory.GetDirectories(stage,"*",SearchOption.AllDirectories).OrderByDescending(d=>d.Length))
                        if(!Directory.EnumerateFileSystemEntries(dir).Any())Directory.Delete(dir,false);
                    if(!Directory.EnumerateFileSystemEntries(stage).Any())Directory.Delete(stage,false);
                }
            }
        }
    }
}
