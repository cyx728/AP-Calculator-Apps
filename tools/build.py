"""Build both native targets from the shared subject catalog and rendered atlas."""
import argparse
import ast
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/"calculus"/"hp"/"BC Calculus.hpappdir"
sys.path[:0]=[str(BASE),str(ROOT/"shared")]
from subjects import STATS,CHEM,EXTRA_STATS,EXTRA_CHEM,CHEM_AXES
from bc_math import TOOLS
from bc_ref import FORMULAS,QUICK_NAMES,QUICK_CARDS,ANGLES,angle_values
from bc_atlas import INDEX,encoded

APPS={"calculus":("BC Calculus","BC 微积分"),"statistics":("AP Statistics","AP 统计"),"chemistry":("AP Chemistry","AP 化学")}
def write(path,data): path.write_text(data,encoding="utf-8",newline="\n")
def lua(value):
    if value is None:return "nil"
    if isinstance(value,bool):return "true" if value else "false"
    if isinstance(value,(int,float)):return repr(value)
    if isinstance(value,str):return json.dumps(value,ensure_ascii=False)
    if isinstance(value,dict):return "{"+",".join("["+lua(k)+"]="+lua(v) for k,v in value.items())+"}"
    return "{"+",".join(lua(v) for v in value)+"}"

def icon(kind,path):
    im=Image.new("RGB",(74,74),"#f2f2f2");d=ImageDraw.Draw(im)
    d.rounded_rectangle((4,4,69,69),radius=9,fill="white",outline="#555555",width=2)
    if kind=="chemistry":
        for y,n in ((18,2),(30,4),(42,4)):
            for i in range(n): d.rectangle((16+i*11,y,25+i*11,y+10),outline="#333333",width=2)
    elif kind=="statistics":
        for i,h in enumerate((13,25,37,21)):d.rectangle((15+11*i,56-h,22+11*i,56),fill=("#444444" if i%2 else "#777777"))
    else:
        import math
        pts=[]
        for i in range(201):
            t=math.pi*i/100;r=20+8*math.cos(3*t);pts.append((37+r*math.cos(t),37-r*math.sin(t)))
        d.line(pts,fill="#303030",width=2)
    im.save(path)

def draw_module():
    src=(BASE/"bc_ui.py").read_text(encoding="utf-8");tree=ast.parse(src)
    functions=("box","line","text","event","title","editor")
    variables=("INK","TEAL","ORANGE","BG","WHITE","MUTED","LINE","SELECT","KEYS","PALETTE")
    pieces=["import hpprime as hp","from ap_data import CAPTION"]
    for node in tree.body:
        if (isinstance(node,ast.FunctionDef) and node.name in functions) or (
            isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in variables):
            pieces.append(ast.get_source_segment(src,node).replace('"BC 微积分"',"CAPTION"))
    return "\n\n".join(pieces)+"\n"

def compile_solver(specs):
    # Expressions come only from the version-controlled subject catalog.
    out=["local SOLVERS={}"]
    for i,spec in enumerate(specs,1):
        _,fields,checks,steps,outputs,_=spec
        out.append("SOLVERS["+str(i)+"]=function(V)")
        env=[]
        for j,(key,_,__,kind) in enumerate(fields,1):
            out.append("local "+key+"="+("csv" if kind=="list" else "num")+"(V["+str(j)+"])")
            env.append(key)
        for c in checks:out.append("assert("+c+",'请检查数据或范围')")
        for k,expr in steps:
            out.append("local "+k+"="+expr)
            env.append(k)
        rows=["{"+lua(l)+",finite("+expr+")}" for l,expr in outputs]
        out.append("return {"+",".join(rows)+"},{"+",".join(k+"="+k for k in env)+"}\nend")
    return "\n".join(out)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--luna",default=os.environ.get("LUNA","luna"));ap.add_argument("--lua-out",type=Path);args=ap.parse_args()
    elements=json.loads((ROOT/"shared"/"elements.json").read_text(encoding="utf-8"))
    for subject,(name,caption) in APPS.items():
        hp=ROOT/subject/"hp"/(name+".hpappdir");hp.mkdir(parents=True,exist_ok=True)
        ti=ROOT/subject/"ti";ti.mkdir(exist_ok=True)
        data=["platform.apilevel='2.0'","local SUBJECT="+lua(subject),"local CAPTION="+lua(caption)]
        if subject=="calculus":
            specs=[(t[0],[(str(i),v,t[2][i],"text") for i,v in enumerate(t[1])]) for t in TOOLS]
            atlas={k:encoded(k) for k in INDEX}
            for key,val in (("SPECS",specs),("TOPICS",[(g,p,[c[0] for c in cards]) for g,p,cards in FORMULAS]),
                            ("QUICKN",QUICK_NAMES),("QUICKC",[[c[0] for c in cards] for cards in QUICK_CARDS]),
                            ("ANGLES",[(d,r,angle_values(i)) for i,(d,r,_) in enumerate(ANGLES)]),("ATLAS",atlas)):
                data.append("local "+key+"="+lua(val))
            solver=(ti/"calculus.lua").read_text(encoding="utf-8")
        else:
            specs=STATS if subject=="statistics" else CHEM
            templates=[(s[0],s[5]) for s in specs]+(EXTRA_STATS if subject=="statistics" else EXTRA_CHEM)
            axes=CHEM_AXES if subject=="chemistry" else []
            for suffix in ("hpapp","hpappnote","hpappprgm"):
                shutil.copyfile(BASE/("BC Calculus."+suffix),hp/(name+"."+suffix))
            shutil.copyfile(ROOT/"shared"/"hp_subject.py",hp/"bc_ui.py")
            shutil.copyfile(ROOT/"shared"/"subject_math.py",hp/"ap_math.py")
            write(hp/"ap_draw.py",draw_module())
            write(hp/"ap_data.py","SUBJECT="+repr(subject)+"\nCAPTION="+repr(caption)+"\nSPECS="+repr(specs)+"\nTEMPLATES="+repr(templates)+"\nAXES="+repr(axes)+"\n")
            for key,val in (("SPECS",[(s[0],s[1]) for s in specs]),("TEMPLATES",templates),("AXES",[(a+1,b+1) for a,b in axes])):
                data.append("local "+key+"="+lua(val))
            if subject=="chemistry":
                ix=[];groups=[]
                for z,s,en,cn,col,row,props in elements:
                    if (z-1)%8==0: groups.append([])
                    ix.append((s,en,cn,col,row,len(groups)-1,len(groups[-1])));groups[-1].append(props)
                loaders=["ELEMENTS="+repr(ix),"def properties(g,i):"]
                for group,vals in enumerate(groups):
                    module="el_g%02d"%group
                    write(hp/(module+".py"),"DATA="+repr(vals)+"\n")
                    loaders.extend(["    if g=="+str(group)+":","        from "+module+" import DATA","        return DATA[i]"])
                write(hp/"el_index.py","\n".join(loaders)+"\n")
                data.append("local ELEMENTS="+lua(elements))
            solver=compile_solver(specs)
        icon(subject,hp/"icon.png")
        contents="\n".join(data)+"\n"+(ROOT/"shared"/"ti_math.lua").read_text(encoding="utf-8")+"\n"+solver+"\n"+(ROOT/"shared"/"ti_ui.lua").read_text(encoding="utf-8")
        if args.lua_out:
            args.lua_out.mkdir(exist_ok=True,parents=True);write(args.lua_out/(subject+".lua"),contents)
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"main.lua";write(source,contents)
            subprocess.run([str(Path(args.luna).resolve()) if Path(args.luna).exists() else args.luna,str(source),str(ti/(name+".tns"))],check=True)
        print(subject,"built")

if __name__=="__main__": main()
