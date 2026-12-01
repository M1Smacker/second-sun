// T179: shows Petrova's own jobs as "Petrova" in Task Manager. It runs the SAME Python (C:\Python312\python312.dll) and the same .venv inside this program.
// It changes no Python file, no Petrova code and no system setting. If the results ever differ from python.exe, use python.exe.
// Use: Petrova.exe [python options: -B -I -u, -X utf8, -W ignore] script.py [arguments]. Workers are started with this program too (petrova_boot.py).
// If the main job is stopped in any way, Windows stops its workers too (a job object).
using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;

[assembly: AssemblyTitle("Petrova")]
[assembly: AssemblyProduct("Petrova (Second Sun)")]
[assembly: AssemblyDescription("Runs Petrova's Python jobs")]
[assembly: AssemblyVersion("1.0.0.0")]

static class Petrova
{
    const string Home = @"C:\Python312", Venv = @"D:\second-sun\.venv\Scripts\python.exe", Boot = @"D:\second-sun\research\stage3\t179\petrova_boot.py";

    [DllImport("kernel32", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr LoadLibraryEx(string path, IntPtr zero, uint flags);
    [DllImport("kernel32", CharSet = CharSet.Ansi, SetLastError = true)] static extern IntPtr GetProcAddress(IntPtr lib, string name);
    [DllImport("kernel32", CharSet = CharSet.Unicode)] static extern IntPtr CreateJobObject(IntPtr attributes, string name);
    [DllImport("kernel32", SetLastError = true)] static extern bool SetInformationJobObject(IntPtr job, int type, byte[] info, int length);
    [DllImport("kernel32", SetLastError = true)] static extern bool AssignProcessToJobObject(IntPtr job, IntPtr process);
    [DllImport("kernel32")] static extern IntPtr GetCurrentProcess();
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] delegate int PyMain(int argc, IntPtr[] argv);

    static int Main(string[] args)
    {
        bool worker = Array.IndexOf(args, "--multiprocessing-fork") >= 0;
        var all = new List<string> { Assembly.GetExecutingAssembly().Location };
        if (worker) all.AddRange(args);
        else
        {
            int i = 0;
            while (i < args.Length && args[i].StartsWith("-"))
            {
                if (args[i] == "-c" || args[i] == "-m" || args[i] == "-") { Console.Error.WriteLine("Petrova runs script files only."); return 2; }
                all.Add(args[i]);
                if ((args[i] == "-X" || args[i] == "-W") && i + 1 < args.Length) all.Add(args[++i]);
                i++;
            }
            if (i >= args.Length) { Console.Error.WriteLine("Use: Petrova.exe [python options] script.py [arguments]"); return 2; }
            all.Add(Boot);
            for (; i < args.Length; i++) all.Add(args[i]);

            IntPtr job = CreateJobObject(IntPtr.Zero, null);            // never closed here: Windows closes it when this program ends, and then stops the workers
            var info = new byte[144];                                   // JOBOBJECT_EXTENDED_LIMIT_INFORMATION (64-bit); LimitFlags is at byte 16
            BitConverter.GetBytes(0x2000u).CopyTo(info, 16);            // JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if (job == IntPtr.Zero || !SetInformationJobObject(job, 9, info, info.Length) || !AssignProcessToJobObject(job, GetCurrentProcess()))
            { Console.Error.WriteLine("The worker safety stop could not be set up, so nothing was started."); return 3; }
        }
        Environment.SetEnvironmentVariable("__PYVENV_LAUNCHER__", Venv);   // the same signal the .venv's own python.exe gives to Python
        IntPtr lib = LoadLibraryEx(Path.Combine(Home, "python312.dll"), IntPtr.Zero, 8);   // 8 = look beside the DLL for what it needs
        if (lib == IntPtr.Zero) { Console.Error.WriteLine("python312.dll could not be loaded: " + Marshal.GetLastWin32Error()); return 4; }
        var run = (PyMain)Marshal.GetDelegateForFunctionPointer(GetProcAddress(lib, "Py_Main"), typeof(PyMain));
        var argv = new IntPtr[all.Count + 1];
        for (int k = 0; k < all.Count; k++) argv[k] = Marshal.StringToHGlobalUni(all[k]);
        return run(all.Count, argv);
    }
}
