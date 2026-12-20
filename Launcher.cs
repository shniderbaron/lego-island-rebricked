using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Windows.Forms;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using System.Runtime.InteropServices;

class Launcher : Form {
    static readonly Color Navy=Color.FromArgb(13,40,65), Blue=Color.FromArgb(13,92,150),
        Paper=Color.FromArgb(247,250,250), Gold=Color.FromArgb(255,200,48);
    static string Root=GameData.Home;
    static string EXE=Path.Combine(Root,"Engine","isle.exe");
    Label status,caption;
    Button cd,iso,folder;
    CheckBox window;
    ProgressBar progress;
    bool busy,ready;
    static Font Face(float size,bool bold=false) {return new Font("Segoe UI",size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel);}
    Label TextAt(string text,int x,int y,int w,int h,float size,bool bold) {
        var t=new Label{Text=text,Bounds=new Rectangle(x,y,w,h),Font=Face(size,bold),ForeColor=Navy,BackColor=Color.Transparent,AutoSize=false,TextAlign=ContentAlignment.MiddleLeft};
        Controls.Add(t);return t;
    }
    Button AddButton(string text,int x,int w,bool primary){
        var b=new Button{Text=text,Bounds=new Rectangle(x,285,w,47),ForeColor=primary?Navy:Blue,
            Font=Face(16,true),FlatStyle=FlatStyle.Flat,BackColor=primary?Gold:Color.White,Cursor=Cursors.Hand,UseVisualStyleBackColor=false};
        b.FlatAppearance.BorderSize=primary?0:1;
        b.FlatAppearance.BorderColor=Color.FromArgb(170,193,201);
        Controls.Add(b);return b;
    }
    public Launcher(){
        Text="LEGO Island RE-BRICKED  /  Local setup";
        Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        FormBorderStyle=FormBorderStyle.FixedSingle;
        MaximizeBox=false;
        StartPosition=FormStartPosition.CenterScreen;
        ClientSize=new Size(640,405);
        BackColor=Paper; DoubleBuffered=true;
        AutoScaleMode=AutoScaleMode.None;
        caption=TextAt("Choose your game files",32,163,570,36,24,true);
        status=TextAt("Insert the LEGO Island CD, select an ISO, or choose a complete game folder. Your original files stay intact.",33,204,570,54,16,false);
        status.ForeColor=Color.FromArgb(58,80,95);
        progress=new ProgressBar{Bounds=new Rectangle(36,263,568,9),Visible=false};
        Controls.Add(progress);
        cd=AddButton("Read CD",35,178,true);
        iso=AddButton("Choose ISO",227,180,false);
        folder=AddButton("Choose folder",421,184,false);
        window=new CheckBox{Text="Play in a window",Font=Face(15),ForeColor=Navy,Bounds=new Rectangle(35,352,210,30),BackColor=Paper};
        Controls.Add(window);
        TextAt("64-bit Windows    /    Local saves",355,351,250,30,14,false).TextAlign=ContentAlignment.MiddleRight;
        cd.Click+=(s,e)=>{
            if(ready){Launch(window.Checked);Close();return;}
            var p=GameData.Disc();
            if(p!=null)Start(p);
            else status.Text="No LEGO Island CD detected. Insert the disc and try again, or select a full ISO or disc folder.";
        };
        iso.Click+=(s,e)=>{using(var dialog=new OpenFileDialog{Title="Choose your LEGO Island disc image",Filter="Disc image (*.iso)|*.iso",RestoreDirectory=true}){
            if(dialog.ShowDialog()==DialogResult.OK)Start(dialog.FileName);
        }};
        folder.Click+=(s,e)=>{using(var dialog=new FolderBrowserDialog{Description="Choose a complete installation, the game disc, or its LEGO folder.",ShowNewFolderButton=false}){
            if(dialog.ShowDialog()==DialogResult.OK)Start(dialog.SelectedPath);
        }};
        AllowDrop=true;
        DragEnter+=(s,e)=>{if(!busy && !ready && e.Data.GetDataPresent(DataFormats.FileDrop))e.Effect=DragDropEffects.Copy;};
        DragDrop+=(s,e)=>{if(!busy && !ready)Start(((string[])e.Data.GetData(DataFormats.FileDrop))[0]);};
        FormClosing+=(s,e)=>{if(busy)e.Cancel=true;};
    }
    protected override void OnPaint(PaintEventArgs e){
        base.OnPaint(e);
        Graphics g=e.Graphics;
        g.SmoothingMode=SmoothingMode.AntiAlias;
        using(var bg=new LinearGradientBrush(new Rectangle(0,0,640,144),Navy,Color.FromArgb(10,100,145),0f))
            g.FillRectangle(bg,0,0,640,144);
        using(var yellow=new SolidBrush(Gold))
        using(var teal=new SolidBrush(Color.FromArgb(24,155,175)))
        using(var white=new SolidBrush(Color.White))
        using(var dark=new SolidBrush(Navy))
        using(var red=new SolidBrush(Color.FromArgb(226,68,50)))
        using(var sky=new SolidBrush(Color.FromArgb(175,228,239)))
        using(var f=Face(42,true))
        using(var small=Face(15,true)){
            g.FillEllipse(yellow,483,20,88,88);
            g.FillRectangle(teal,0,111,640,33);
            for(int i=0;i<8;i++)g.FillRectangle(sky,403+i*33,118+(i%3)*8,24,2);
            g.FillPolygon(dark,new[]{new Point(405,129),new Point(466,97),new Point(555,93),new Point(630,129)});
            g.FillPolygon(white,new[]{new Point(472,99),new Point(482,46),new Point(506,46),new Point(516,99)});
            g.FillPolygon(red,new[]{new Point(475,81),new Point(478,66),new Point(510,66),new Point(513,81)});
            g.FillRectangle(dark,476,41,36,9);
            g.FillRectangle(white,483,25,22,16);
            g.FillRectangle(yellow,486,27,16,12);
            g.FillPolygon(red,new[]{new Point(475,26),new Point(494,13),new Point(513,26)});
            g.FillRectangle(dark,490,87,8,12);
            g.FillRectangle(white,526,85,31,16);
            g.FillPolygon(red,new[]{new Point(521,86),new Point(539,72),new Point(561,86)});
            g.FillRectangle(dark,534,90,6,7);
            g.FillRectangle(dark,547,90,6,7);
            g.DrawString("LEGO Island",f,white,28,34);
            g.DrawString("R E - B R I C K E D     /     F A N   P R O J E C T",small,yellow,35,15);
            for(int i=0;i<4;i++)g.FillRectangle(i==1?white:sky,363+i*13,111+i*7,12+i*2,2);
        }
    }
    void SetReady(){
        ready=true; cd.Text="Play now";
        iso.Visible=folder.Visible=false;
        caption.Text="Ready to play";
        status.Text="All 46 required files are in the local GameData folder. The CD is no longer needed.";
    }
    async void Start(string path){
        if(busy||ready)return;
        busy=true;
        cd.Enabled=iso.Enabled=folder.Enabled=false;
        progress.Visible=true; progress.Value=0;
        caption.Text="Copying game data";
        status.Text="Checking disc layout…";
        try{
            int last=-1;
            await Task.Run(()=>GameData.Import(path,(pct,name)=>{
                if(pct==last)return;
                last=pct;
                BeginInvoke(new Action(()=>{progress.Value=pct; if(!ready)status.Text=pct+"%   /   "+name;}));
            }));
            caption.Text="Building the island from your copy";
            status.Text="Preparing characters, scenery and the opening. The first build can take a few minutes.";
            progress.Style=ProgressBarStyle.Marquee;
            await Task.Run((Action)BuildWorld);
            SetReady();
        }catch(Exception ex){
            caption.Text=Directory.Exists(GameData.Content)?"Local build incomplete":"Couldn’t import this copy";
            status.Text=ex.Message;
        }finally{
            busy=false; progress.Visible=false; progress.Style=ProgressBarStyle.Blocks;
            cd.Enabled=iso.Enabled=folder.Enabled=true;
        }
    }
    static bool HasWorld(){
        return new[]{"Island.bin","Cast.bin","Fly.cam"}.All(n=>File.Exists(Path.Combine(Root,"Engine",n)));
    }
    static void BuildWorld(){
        if(HasWorld())return;
        string script=Path.Combine(Root,"BuildWorld.py");
        if(!File.Exists(script))throw new IOException("The local world builder is missing. Re-extract the project files.");
        string python=Path.Combine(Root,"Runtime","python.exe");
        if(!File.Exists(python))throw new IOException("Missing runtime. Extract the entire Windows ZIP before starting.");
        var psi=new ProcessStartInfo(python,"-I -B -u \""+script+"\""){
            UseShellExecute=false,CreateNoWindow=true,WorkingDirectory=Root,
            RedirectStandardOutput=true,RedirectStandardError=true};
        using(var worker=Process.Start(psi)){
            var stdout=worker.StandardOutput.ReadToEndAsync();
            var stderr=worker.StandardError.ReadToEndAsync();
            worker.WaitForExit();
            File.WriteAllText(Path.Combine(Root, "Build.log"), stdout.Result+Environment.NewLine+stderr.Result);
            if(worker.ExitCode!=0||!HasWorld())throw new IOException("World build failed. Your files are safe. See Build.log. Retry with Setup.exe.");
        }
    }
    static void Launch(bool windowed){
        if(!HasWorld())throw new IOException("Build the island from the local game data first.");
        var ini=windowed?"Windowed.ini":"Remastered.ini";
        if(!File.Exists(EXE)||!File.Exists(Path.Combine(Root,ini)))throw new IOException("Missing engine or settings. Keep all the files in the same folder.");
        Directory.CreateDirectory(Path.Combine(Root,"Saves"));
        var psi=new ProcessStartInfo(EXE,"--ini "+ini){UseShellExecute=false,WorkingDirectory=Root};
        psi.EnvironmentVariables["SDL_GPU_DRIVER"]="direct3d12";
        Process.Start(psi);
    }
    [STAThread] static int Main(string[] args) {
        Directory.SetCurrentDirectory(Root);
        bool quiet=args.Length>0 && args[0].StartsWith("--");
        try{
            if(args.Length==2 && args[0]=="--import"){
                GameData.Import(args[1],(p,n)=>{});
                return GameData.Check(GameData.Content)==null?0:3;
            }
            if(args.Length==1 && args[0]=="--check")return GameData.Check(GameData.Content)==null?0:3;
            if(args.Length==1 && args[0]=="--build-world"){
                if(GameData.Check(GameData.Content)!=null)return 3;
                BuildWorld();
                return 0;
            }
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            if(args.Length==1 && args[0]=="--preview"){
                using(var ui=new Launcher())
                using(var bitmap=new Bitmap(ui.Width,ui.Height)){
                    ui.ShowInTaskbar=false;
                    ui.StartPosition=FormStartPosition.Manual;
                    ui.Location=new Point(-12000,-12000);
                    ui.Opacity=0;
                    ui.Show();
                    Application.DoEvents();
                    ui.DrawToBitmap(bitmap,new Rectangle(0,0,ui.Width,ui.Height));
                    bitmap.Save("Setup-preview.png");
                }
                return 0;
            }
            if(Directory.Exists(GameData.Content)){
                string error=GameData.Check(GameData.Content);
                if(error!=null)throw new IOException(error+". Move the incomplete GameData folder aside before importing again.");
                BuildWorld();
                Launch((Control.ModifierKeys&Keys.Shift)!=0 || args.Contains("--window"));
                return 0;
            }
            var form=new Launcher();
            string src=args.Length>0 && !quiet?args[0]:null;
            if(src==null)src=GameData.Disc();
            if(src==null && GameData.IsDisc(Root))src=Root;
            if(src==null){
                var candidates=Directory.GetFiles(Root,"*.iso");
                if(candidates.Length==1)src=candidates[0];
            }
            form.window.Checked=args.Contains("--window");
            if(src!=null)form.Shown+=(s,e)=>form.Start(src);
            Application.Run(form);
            return 0;
        }catch(Exception ex){
            if(quiet)File.WriteAllText("Setup-error.txt",ex.Message);
            else MessageBox.Show(ex.Message,"LEGO Island",MessageBoxButtons.OK,MessageBoxIcon.Warning);
            return 2;
        }
    }
}
