"""Check the exact Lua supplied to Luna against the independent desktop execution."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"shared"),str(ROOT/"calculus"/"hp"/"BC Calculus.hpappdir")]
import bc_math
import subject_math
from subjects import STATS,CHEM

def lua(v):
    if isinstance(v,(tuple,list)):return "{"+",".join(lua(t) for t in v)+"}"
    if v is None:return '"未定义"'
    return json.dumps(v,ensure_ascii=False)

def verify(dir,exe):
    for subject,specs in (("calculus",bc_math.TOOLS),("statistics",STATS),("chemistry",CHEM)):
        generated=(dir/(subject+".lua")).read_text(encoding="utf-8")
        cases=[]
        for i,s in enumerate(specs):
            vals=s[2] if subject=="calculus" else [x[2] for x in s[1]]
            out=(bc_math.solve(i,vals) if subject=="calculus" else subject_math.solve(s,vals))[0]
            cases.append((i,vals,[y for _,y in out]))
        extra=([(0,["2","0","0","pi"]),(3,["8*t-t^2","-t+sqrt(t^1.2+20)","2","0","3","6"]),
                (4,["(x+0.35)^2*(x-0.7)","0","-1","1"])] if subject=="calculus"
               else [(3,["3,5,8,9","4,7,10,12","0",".95"])] if subject=="statistics"
               else [(2,["1","1",".055","16","10"])])
        for i,vals in extra:
            out=(bc_math.solve(i,vals) if subject=="calculus" else subject_math.solve(specs[i],vals))[0]
            cases.append((i,vals,[y for _,y in out]))
        checks=[]
        for i,params,want in cases:
            get=("calculus("+str(i+1)+","+lua(params)+",3)" if subject=="calculus" else "SOLVERS["+str(i+1)+"]("+lua(params)+")")
            checks.append("check("+get+","+lua(want)+","+str(i+1)+")")
        prefix="on={};platform={window={width=function()return 320 end,height=function()return 232 end,invalidate=function()end}}\n"
        body="""
local function check(out,expected,id)
  assert(#out==#expected,"row count "..id)
  for i,v in ipairs(expected) do
    local y=out[i][2]
    if type(v)=="number" then assert(math.abs(y-v)<0.000008*math.max(1,math.abs(v)),"numeric mismatch "..id.."/"..i)
    else assert(y==v,"undefined mismatch") end
  end
end
"""
        suffix="""
local painter=setmetatable({},{__index=function()return function()end end})
for i=1,#SPECS do sel=i;clear();openview("num");on.paint(painter);assert(rows and not err);openview("plot");on.paint(painter) end
if SUBJECT=="calculus" then
 for i,g in ipairs(TOPICS) do for j=1,#g[3] do group=i;card=j;view="card";on.paint(painter) end end
 for i=1,#ANGLES do angle=i;qgroup=1;view="quick";on.paint(painter);view="circle";on.paint(painter) end
elseif SUBJECT=="chemistry" then
 for i=1,118 do z=i;view="element";on.paint(painter) end
end
print(SUBJECT.." Lua checks passed")
"""
        with tempfile.TemporaryDirectory() as tmp:
            script=Path(tmp)/"check.lua"
            script.write_text(prefix+generated+body+"\n".join(checks)+suffix,encoding="utf-8")
            subprocess.run([exe,str(script)],check=True)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("directory",type=Path);p.add_argument("--lua",default="texlua")
    args=p.parse_args();verify(args.directory,args.lua)
