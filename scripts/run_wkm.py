import os
_p = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partG\wk_mesh_family.py"
exec(compile(open(_p).read(), _p, "exec"))
result = build_all()
print("\n".join(str(x) for x in result[-15:]))
