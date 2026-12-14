# Revit-side helper: run Blender (factory settings, no add-ons) in the background
import System, os
BL = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
G = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partG"
def blrun(args, log, timeout=580, wait=True):
    psi = System.Diagnostics.ProcessStartInfo()
    psi.FileName = "cmd.exe"
    psi.Arguments = '/c ""%s" --factory-startup %s > "%s" 2>&1"' % (BL, args, log)
    psi.UseShellExecute = False; psi.CreateNoWindow = True
    p = System.Diagnostics.Process.Start(psi)
    if not wait: return "started pid %d" % p.Id
    ok = p.WaitForExit(int(timeout * 1000))
    txt = open(log).read() if os.path.exists(log) else ""
    return ("EXIT %s" % (p.ExitCode if ok else "TIMEOUT")) + "\n" + txt[-3000:]
def tail(log, n=2500):
    return open(log).read()[-n:] if os.path.exists(log) else "no log"
