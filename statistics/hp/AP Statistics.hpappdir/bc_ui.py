"""Statistics and Chemistry user interface for the native Prime app view keys."""
from ap_draw import box,line,text,event,title,editor,INK,WHITE,BG,MUTED,SELECT,LINE
from ap_data import SUBJECT,SPECS,TEMPLATES,AXES
from ap_math import solve
import math

def short(v):
    return "%.7g"%v if isinstance(v,(float,int)) else str(v)

def choose(names,sel):
    first=max(0,min(sel-2,len(names)-7))
    for j,name in enumerate(names[first:first+7]):
        y=49+23*j
        box(6,y,308,21,WHITE)
        if first+j==sel: box(6,y,3,21,INK)
        text(13,y+2,name,INK,2,295)
    return first

def wrap(s):
    lines,buf=[], ""
    width=0
    for c in s:
        w=13 if ord(c)>255 else 7
        if width+w>288 and buf:
            lines.append(buf)
            buf,width="",0
        buf+=c
        width+=w
    if buf: lines.append(buf)
    return lines

def templates():
    selected,reading,scroll=0,False,0
    names=[v[0] for v in TEMPLATES]
    while True:
        title("解题模板",names[selected] if reading else "选择题型")
        if reading:
            rows=wrap(TEMPLATES[selected][1])
            box(6,50,308,158,WHITE)
            for i,s in enumerate(rows[scroll:scroll+7]): text(12,56+i*21,s,INK,2,298)
            text(7,221,"上下滚动，左右换题型，Num 返回目录",MUTED,1)
        else:
            first=choose(names,selected)
            text(7,221,"上下选题型，Enter 阅读",MUTED,1)
        k,x,y=event()
        if k in (0,1,5,10): return k
        if reading:
            if k in (4,11): reading=False
            elif k in (2,12): scroll=max(0,min(max(0,len(rows)-7),scroll+(-1 if k==2 else 1)))
            elif k in (7,8): selected=(selected+(-1 if k==7 else 1))%len(names);scroll=0
        else:
            if k==4: return 1
            if k in (2,12): selected=(selected+(-1 if k==2 else 1))%len(names)
            elif k in (30,6) or (k==-2 and 49<=y<210):
                if k==-2: selected=min(len(names)-1,first+(y-49)//23)
                reading,scroll=True,0

def periodic():
    from el_index import ELEMENTS,properties
    selected,details,scroll=0,False,0
    positions={(e[3],e[4]):i for i,e in enumerate(ELEMENTS)}
    while True:
        symbol,eng,cn,col,row,offset,size=ELEMENTS[selected]
        title("元素属性" if details else "元素周期表",str(selected+1)+"  "+symbol+"  "+cn+"  "+eng)
        if details:
            pairs=properties(offset,size)
            for j,(label,value) in enumerate(pairs[scroll:scroll+8]):
                y=49+j*20
                box(5,y,310,19,WHITE)
                text(8,y+2,label,MUTED,1,146)
                text(155,y+1,value,INK,2,158)
            text(7,220,"上下滚动，左右换元素，Num 返回周期表",MUTED,1)
        else:
            for i,(sym,_,__,c,r,___,____) in enumerate(ELEMENTS):
                xx,yy=7+(c-1)*17,53+(r-1)*16+(4 if r>=8 else 0)
                box(xx,yy,16,15,SELECT if i==selected else WHITE)
                if i==selected: line(xx,yy+14,xx+14,yy+14,INK)
                text(xx+1,yy,sym,INK,1,15)
            text(8,212,"方向键选择，Enter 查属性。数字键按原子序数跳转。",MUTED,1)
        k,x,y=event()
        if k in (0,1,5,10): return k
        if details:
            if k in (4,11): details=False
            elif k in (2,12): scroll=max(0,min(max(0,len(pairs)-8),scroll+(-1 if k==2 else 1)))
            elif k in (7,8): selected=(selected+(-1 if k==7 else 1))%118;scroll=0
        else:
            if k==4: return 1
            if k in (7,8): selected=(selected+(-1 if k==7 else 1))%118
            elif k in (2,12):
                for i in range(1,10):
                    dest=(col,1+(row-1+(-i if k==2 else i))%9)
                    if dest in positions: selected=positions[dest];break
            elif k in (6,30): details,scroll=True,0
            elif k==-2 and x>=7 and y>=53:
                rr=(y-53-(4 if y>=169 else 0))//16+1
                pos=((x-7)//17+1,rr)
                if pos in positions: selected=positions[pos];details,scroll=True,0
            elif k in (32,33,34,37,38,39,42,43,44,47):
                digit={32:7,33:8,34:9,37:4,38:5,39:6,42:1,43:2,44:3,47:0}[k]
                val=editor("按原子序数查找",str(digit),"输入 1 至 118。先按右键可在现有数字后续写。")
                if val:
                    try: selected=max(0,min(117,int(val)-1));details,scroll=True,0
                    except ValueError: pass

def plot(index,spec,inputs,results,env):
    pts=[]
    extra=[]
    joined=True
    if SUBJECT=="chemistry":
        fi,oi=AXES[index]
        center=float(inputs[fi])
        low,high=sorted((center*.5,center*1.5)) if center else (-1,1)
        for j in range(33):
            x=low+(high-low)*j/32
            vals=list(inputs);vals[fi]=str(x)
            try: pts.append((x,solve(spec,vals)[0][oi][1]))
            except ValueError: pass
        legend=spec[1][fi][1]+" → "+spec[4][oi][0]
    elif index==5:
        pts=list(enumerate(env["o"],1));extra=list(enumerate(env["e"],1))
        legend="实线为观察频数，虚线为期望频数"
    elif index==6:
        pts=list(zip(env["x"],env["y"]))
        extra=[(x,env["a"]+env["b"]*x) for x in (min(env["x"]),max(env["x"]))]
        joined=False;legend="观察点与最小二乘回归直线"
    elif index==8:
        nn=int(env["n"]);step=max(1,(nn+99)//100)
        pts=[(k,env["binpdf"](nn,env["p"],k)) for k in range(0,nn+1,step)]
        joined=False;legend="成功次数与概率质量"
    elif index==9:
        nums=env["x"];pts=[(x,nums.count(x)) for x in sorted(set(nums))]
        joined=False;legend="数值与出现频数"
    else:
        df=env.get("df")
        for j in range(65):
            x=-4+j/8
            y=(1+x*x/df)**(-(df+1)/2) if df else math.exp(-x*x/2)
            pts.append((x,y))
        legend="横轴为标准分，纵轴为相对密度"
        if index==7:
            for v in ((env["a"]-env["mu"])/env["s"],(env["b"]-env["mu"])/env["s"]):
                if -4<=v<=4: extra.append((v,math.exp(-v*v/2)))
        else:
            v=env.get("t",env.get("z",0))
            if -4<=v<=4: extra=[(v,(1+v*v/df)**(-(df+1)/2) if df else math.exp(-v*v/2))]
    if not pts: return
    allp=pts+extra
    xs=[p[0] for p in allp];ys=[p[1] for p in allp]
    x0,x1=min(xs),max(xs);y0,y1=min(ys),max(ys)
    if x0==x1: x0-=1;x1+=1
    if y0==y1: y0-=1;y1+=1
    box(30,55,275,140,WHITE)
    def pix(p): return 34+int(265*(p[0]-x0)/(x1-x0)),188-int(127*(p[1]-y0)/(y1-y0))
    for k,ps in enumerate((pts,extra)):
        prev=None
        for j,p in enumerate(ps):
            x,y=pix(p)
            if prev and ((not k and joined) or (k and index in (5,6))):
                line(prev[0],prev[1],x,y,INK if not k else MUTED)
            if not joined or k or len(ps)<10: box(x-1,y-1,3,3,INK if not k else MUTED)
            prev=(x,y)
    text(8,198,short(x0)+"  …  "+short(x1),MUTED,1,150)
    text(160,198,short(y0)+"  …  "+short(y1),MUTED,1,150)
    text(8,219,legend,MUTED,1,305)

def run(page=0):
    names=[s[0] for s in SPECS]+(["元素周期表"] if SUBJECT=="chemistry" else [])+["解题模板"]
    params=[[f[2] for f in spec[1]] for spec in SPECS]
    sel,cur=0,0
    try:
        with open("apstate.txt") as f: lines=f.read().splitlines()
        if len(lines)==len(SPECS)+1:
            sel=max(0,min(len(names)-1,int(lines[0])))
            for j,l in enumerate(lines[1:]):
                fields=l.split("|")
                if len(fields)==len(params[j]):params[j]=fields
    except (OSError,ValueError): pass
    def save():
        try:
            with open("apstate.txt","w") as f: f.write(str(sel)+"\n"+"\n".join("|".join(p) for p in params))
        except OSError: pass
    cache=None
    while True:
        if page==0:
            title("工具","选择工具");first=choose(names,sel)
            text(7,221,"上下键选择，Num 或 Enter 打开",MUTED,1)
        elif sel>=len(SPECS):
            key=templates() if sel==len(names)-1 else periodic()
            if key!=1: save();return
            page=0;continue
        else:
            spec=SPECS[sel]
            if cache is None:
                try: results,env=solve(spec,params[sel]);cache=(results,env,"")
                except ValueError as ex:cache=([],{},str(ex))
            results,env,error=cache
            title("参数与结果" if page==1 else "图形",spec[0])
            if page==1:
                entries=list(zip([f[1] for f in spec[1]],params[sel]))+results
                first=max(0,min(cur-2,len(entries)-8))
                for j,(k,v) in enumerate(entries[first:first+8]):
                    y=49+j*20;box(6,y,308,19,WHITE)
                    if first+j==cur:box(6,y,3,19,INK)
                    text(12,y+1,k,INK,1,163);text(177,y+1,short(v),MUTED,2,132)
                text(8,221,error or "上下滚动，按 Enter 编辑输入值",MUTED,1)
            elif error: text(8,80,error,MUTED)
            else: plot(sel,spec,params[sel],results,env)
        k,x,y=event()
        if k in (0,4,5,10): save();return
        if k in (1,6,11): page={1:0,6:2,11:1}[k];cur=0;continue
        if page==0:
            if k in (2,12):sel=(sel+(-1 if k==2 else 1))%len(names);cache=None
            elif k==30 or (k==-2 and 49<=y<210):
                if k==-2:sel=min(len(names)-1,first+(y-49)//23)
                page,cur,cache=1,0,None;save()
        elif page==1:
            if k in (2,12):cur=max(0,min(len(entries)-1,cur+(-1 if k==2 else 1)))
            elif k==30 or (k==-2 and 49<=y<209):
                if k==-2:cur=min(len(entries)-1,first+(y-49)//20)
                if cur<len(spec[1]):
                    value=editor(spec[1][cur][1],params[sel][cur],"列表用英文逗号分隔。小数和分数均可。")
                    if value is not None:params[sel][cur]=value;cache=None;save()
