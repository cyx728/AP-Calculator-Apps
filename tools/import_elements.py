"""Export documented mendeleev data into the offline, portable element catalog."""
import json
import sqlite3
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SYMBOL_NAMES="""氢 氦 锂 铍 硼 碳 氮 氧 氟 氖 钠 镁 铝 硅 磷 硫 氯 氩 钾 钙 钪 钛 钒 铬 锰 铁 钴 镍 铜 锌 镓 锗 砷 硒 溴 氪 铷 锶 钇 锆 铌 钼 锝 钌 铑 钯 银 镉 铟 锡 锑 碲 碘 氙 铯 钡 镧 铈 镨 钕 钷 钐 铕 钆 铽 镝 钬 铒 铥 镱 镥 铪 钽 钨 铼 锇 铱 铂 金 汞 铊 铅 铋 钋 砹 氡 钫 镭 锕 钍 镤 铀 镎 钚 镅 锔 锫 锎 锿 镄 钔 锘 铹 𬬻 𬭊 𬭳 𬭛 𬭶 鿏 𫟼 𬬭 鿔 鿭 𫓧 镆 𫟷 鿬 鿫""".split()

def value(x):
    return "未收录" if x is None else format(x,".7g") if isinstance(x,(int,float)) else str(x)

def export(path):
    db=sqlite3.connect(path)
    db.row_factory=sqlite3.Row
    elements=[]
    assert len(SYMBOL_NAMES)==118
    for e in db.execute("select * from elements order by atomic_number"):
        z=e["atomic_number"]
        group=e["group_id"]
        column=group or (z-57+3 if z<=71 else z-89+3)
        row=e["period"]
        if 57<=z<=71 or 89<=z<=103:
            column=z-(57 if z<=71 else 89)+3
            row=8 if z<=71 else 9
        fields=[["周期 / 族 / 区块",str(e["period"])+" / "+(str(group) if group else "内过渡")+" / "+e["block"]],
                ["电子排布",e["electronic_configuration"] or "未收录"]]
        for key,label in (("atomic_weight","质量表列值 / u"),("atomic_radius","原子半径 Slater / pm"),
                          ("atomic_radius_rahm","计算半径 Rahm / pm"),("covalent_radius_cordero","共价半径 Cordero / pm"),
                          ("vdw_radius","范德华半径 / pm"),("metallic_radius","金属半径 / pm"),
                          ("en_pauling","电负性 Pauling"),("electron_affinity","电子亲和能 / eV"),
                          ("density","密度 / g/cm³"),("specific_heat_capacity","比热 / J/(g K)"),
                          ("thermal_conductivity","热导率 / W/(m K)"),("heat_of_formation","气相生成焓 / kJ/mol"),
                          ("dipole_polarizability","偶极极化率 / a₀³"),("discovery_year","发现年份")):
            fields.append([label,value(e[key])])
        for i in db.execute("select * from ionizationenergies where atomic_number=? and ion_charge in (0,1) order by ion_charge",(z,)):
            if i["ionization_energy"] is not None:
                label=("第一" if i["ion_charge"]==0 else "第二")+"电离能 / kJ/mol"
                tag="（理论）" if i["is_theoretical"] else "（半经验）" if i["is_semi_empirical"] else ""
                fields.append([label,value(i["ionization_energy"]*96.48533212)+tag])
        if not any("第一电离能" in k for k,v in fields): fields.append(["第一电离能 / kJ/mol","未收录"])
        states=[str(o[0]) for o in db.execute("select oxidation_state from oxidationstates where atomic_number=? and category='main' order by oxidation_state",(z,))]
        fields.append(["主要氧化态",", ".join(states) or "未收录"])
        for p in db.execute("select * from phasetransitions where atomic_number=? order by id",(z,)):
            name=p["allotrope"] or ""
            if p["melting_point"] is not None: fields.append(["熔点 / K "+name,value(p["melting_point"])])
            if p["boiling_point"] is not None: fields.append(["升华点 / K "+name if p["is_sublimation_point"] else "沸点 / K "+name,value(p["boiling_point"])])
        for ion in db.execute("select * from ionicradii where atomic_number=? and ionic_radius is not null order by charge,coordination,spin",(z,)):
            q=ion["charge"]
            name=e["symbol"]+str(abs(q))+("+" if q>0 else "−")
            fields.append([name+" 配位 "+str(ion["coordination"] or "")+" "+str(ion["spin"] or ""),value(ion["ionic_radius"])+" pm"])
        elements.append([z,e["symbol"],e["name"],SYMBOL_NAMES[z-1],column,row,fields])
    assert [e[0] for e in elements]==list(range(1,119))
    (ROOT/"shared"/"elements.json").write_text(json.dumps(elements,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    print(len(elements),"elements",sum(len(e[-1]) for e in elements),"property rows")

if __name__=="__main__": export(sys.argv[1])
