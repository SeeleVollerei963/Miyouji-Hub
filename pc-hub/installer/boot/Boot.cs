using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Threading.Tasks;
using System.Windows.Forms;

[assembly: AssemblyTitle("\u7c73\u6e38\u59ec\u4e2d\u67a2 \u5b89\u88c5\u7a0b\u5e8f")]
[assembly: AssemblyProduct("\u7c73\u6e38\u59ec\u4e2d\u67a2")]
[assembly: AssemblyCompany("SeeleAgest")]
[assembly: AssemblyVersion("1.16.0.0")]
[assembly: AssemblyFileVersion("1.16.0.0")]
[assembly: AssemblyDescription("\u7c73\u6e38\u59ec\u4e2d\u67a2 \u5c40\u57df\u7f51\u6570\u636e\u8def\u7531\u5668")]

namespace MiYouJiBoot
{
    internal static class Program
    {
        private const string AppName = "\u7c73\u6e38\u59ec\u4e2d\u67a2";
        private const string Preparing = "\u6b63\u5728\u51c6\u5907\u5b89\u88c5\u7a0b\u5e8f\u2026";
        private const string ErrorTitle = "\u7c73\u6e38\u59ec\u4e2d\u67a2";

        [STAThread]
        private static void Main(string[] args)
        {
            bool extractOnly = false;
            string extractDir = null;
            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "--extract" && i + 1 < args.Length)
                {
                    extractOnly = true;
                    extractDir = args[i + 1];
                }
            }

            string temp = MakeWorkDir();
            string inner = Path.Combine(temp, "Installer");

            if (extractOnly)
            {
                KillRunningApp();
            ZipTo(inner, extractDir);
                return;
            }

            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);

            using (var splash = new Splash())
            {
                splash.Show();
                Application.DoEvents();

                Task.Run(() => { KillRunningApp(); ZipTo(inner, null); }).ContinueWith(t =>
                {
                    splash.Invoke((Action)(() =>
                    {
                        if (t.IsFaulted)
                        {
                            string msg = t.Exception == null ? "unknown" : t.Exception.InnerException == null ? t.Exception.Message : t.Exception.InnerException.Message;
                            MessageBox.Show(msg, ErrorTitle, MessageBoxButtons.OK, MessageBoxIcon.Error);
                            splash.Close();
                            return;
                        }
                        string exe = Path.Combine(inner, "MiyoujiHubInstaller.exe");
                        try
                        {
                            ProcessStartInfo psi = new ProcessStartInfo(exe);
                            psi.WorkingDirectory = inner;
                            psi.UseShellExecute = false;
                            psi.CreateNoWindow = true;
                            Process.Start(psi);
                        }
                        catch (Exception ex)
                        {
                            MessageBox.Show(ex.Message, ErrorTitle, MessageBoxButtons.OK, MessageBoxIcon.Error);
                        }
                        splash.Close();
                    }));
                });
                Application.Run(splash);
            }
        }

        private static string MakeWorkDir()
        {
            string[] roots = new string[]
            {
                Path.GetTempPath(),
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                AppDomain.CurrentDomain.BaseDirectory
            };
            foreach (string root in roots)
            {
                try
                {
                    if (string.IsNullOrEmpty(root))
                    {
                        continue;
                    }
                    string dir = Path.Combine(root, "MiYouJiSetup-" + Guid.NewGuid().ToString("N").Substring(0, 8));
                    Directory.CreateDirectory(dir);
                    return dir;
                }
                catch
                {
                }
            }
            string fallback = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "MiYouJiSetup");
            Directory.CreateDirectory(fallback);
            return fallback;
        }

        private static void KillRunningApp()
    {
        try
        {
            foreach (var name in new[] { "MiyoujiHub", "MiyoujiHubInstaller" })
            {
                foreach (var proc in System.Diagnostics.Process.GetProcessesByName(name))
                {
                    try
                    {
                        proc.CloseMainWindow();
                        if (!proc.WaitForExit(1500)) proc.Kill();
                        proc.WaitForExit(2000);
                    }
                    catch { }
                }
            }
            System.Threading.Thread.Sleep(400);
        }
        catch { }
    }

    private static void ZipTo(string targetDir, string directDir)
        {
            string dest = directDir ?? targetDir;
            Directory.CreateDirectory(dest);
            string zip = ResourcePath();
            using (var z = ZipFile.OpenRead(zip))
            {
                foreach (var e in z.Entries)
                {
                    string name = e.FullName.Replace('/', '\\');
                    string target = Path.Combine(dest, name);
                    if (string.IsNullOrEmpty(e.Name))
                    {
                        Directory.CreateDirectory(target);
                        continue;
                    }
                    string parent = Path.GetDirectoryName(target);
                    if (!string.IsNullOrEmpty(parent))
                    {
                        Directory.CreateDirectory(parent);
                    }
                    e.ExtractToFile(target, true);
                }
            }
        }

        private static string ResourcePath()
        {
            string side = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "payload.zip");
            if (File.Exists(side))
            {
                return side;
            }
            Assembly asm = Assembly.GetExecutingAssembly();
            string res = null;
            foreach (string n in asm.GetManifestResourceNames())
            {
                if (n.EndsWith("payload.zip", StringComparison.OrdinalIgnoreCase))
                {
                    res = n;
                    break;
                }
            }
            if (res == null)
            {
                throw new InvalidOperationException("embedded payload.zip missing");
            }
            string tmp = Path.Combine(Path.GetDirectoryName(Path.GetTempPath()) ?? ".", "miyouji-boot-" + Guid.NewGuid().ToString("N") + ".zip");
            try
            {
                using (Stream s = asm.GetManifestResourceStream(res))
                using (FileStream f = File.Create(tmp))
                {
                    s.CopyTo(f);
                }
            }
            catch
            {
                tmp = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "miyouji-boot.zip");
                using (Stream s = asm.GetManifestResourceStream(res))
                using (FileStream f = File.Create(tmp))
                {
                    s.CopyTo(f);
                }
            }
            return tmp;
        }
    }

    internal sealed class Splash : Form
    {
        public Splash()
        {
            FormBorderStyle = FormBorderStyle.None;
            StartPosition = FormStartPosition.CenterScreen;
            Size = new Size(360, 120);
            BackColor = Color.White;
            TopMost = true;
            try { Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
            var label = new Label();
            label.Text = Program_Preparing;
            label.AutoSize = false;
            label.TextAlign = ContentAlignment.MiddleCenter;
            label.Dock = DockStyle.Fill;
            label.Font = new Font("Microsoft YaHei UI", 11f);
            label.ForeColor = Color.FromArgb(31, 35, 40);
            Controls.Add(label);
            Paint += (s, e) =>
            {
                using (var pen = new Pen(Color.FromArgb(229, 231, 235), 1))
                {
                    e.Graphics.DrawRectangle(pen, 0, 0, Width - 1, Height - 1);
                }
            };
        }

        private const string Program_Preparing = "\u6b63\u5728\u51c6\u5907\u5b89\u88c5\u7a0b\u5e8f\u2026";
    }
}
