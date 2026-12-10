"""Package the six built applications as the assets for their individual releases."""
import argparse
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def package(out,version):
    out.mkdir(parents=True,exist_ok=True)
    for subject,name in (("calculus","BC Calculus"),("statistics","AP Statistics"),("chemistry","AP Chemistry")):
        hp=ROOT/subject/"hp"/(name+".hpappdir")
        zip_path=out/(name.replace(" ","-")+"-hp-"+version+".zip")
        items=sorted(p for p in hp.iterdir() if p.is_file() and p.name not in ("apstate.txt","bcstate.txt"))
        with zipfile.ZipFile(zip_path,"w") as z:
            for p in items:
                info=zipfile.ZipInfo(hp.name+"/"+p.name,(2026,1,1,0,0,0))
                info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
                z.writestr(info,p.read_bytes())
        with zipfile.ZipFile(zip_path) as z:
            assert z.testzip() is None
            for p in items:assert z.read(hp.name+"/"+p.name)==p.read_bytes()
        ti_path=out/(name.replace(" ","-")+"-ti-"+version+".tns")
        shutil.copyfile(ROOT/subject/"ti"/(name+".tns"),ti_path)
        for asset in (zip_path,ti_path):
            print(asset.name,hashlib.sha256(asset.read_bytes()).hexdigest())

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);p.add_argument("--version",default="v1.0.0")
    a=p.parse_args();package(a.output,a.version)
