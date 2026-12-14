# Runs the ANSORI site worker build inside Revit:  exec(open(r"...\05_code\partF\run_wk.py").read())
import System
p = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partF\wk_build.py"
g = {"__revit__": __revit__, "__name__": "wk"}
out = []
try:
    exec(compile(System.IO.File.ReadAllText(p), p, "exec"), g)
    out = g["build_all"]()
except Exception as e:
    import traceback
    out = list(g.get("LOGQ", [])) + ["EXC " + traceback.format_exc()[-1800:]]
for line in out[-60:]:
    print(line)
