"""Native HP Prime LCD, touch screen and physical view keys."""
import hpprime as hp
from bc_math import TOOLS, fmt, solve
from bc_plot import scene, window

INK=0x181818
TEAL=0x303030
ORANGE=0x585858
BG=0xF1F1F1
WHITE=0xFFFFFF
MUTED=0x575757
LINE=0xB5B5B5
SELECT=0xE4E4E4
POS=0xABABAB
NEG=0xD6D6D6
MENU=tuple((t[0],t[3]) for t in TOOLS)+(
    ("BC 公式表","按主题查公式、适用条件和收敛区间。"),
    ("特殊值速查","查特殊角、反三角主值、指数对数和常用极限。"),
)


def box(x,y,w,h,color):
    hp.fillrect(0,int(x),int(y),int(w),int(h),color,color)


def line(x,y,xx,yy,color):
    hp.line(0,int(x),int(y),int(xx),int(yy),color)


def text(x,y,s,color=INK,size=2,width=315):
    s=str(s).replace('"', "'").replace("\n"," ")
    hp.eval('TEXTOUT_P("%s",G0,%d,%d,%d,RGB(%d,%d,%d),%d)' %
            (s,x,y,size,color>>16,(color>>8)&255,color&255,max(1,width)))


def event():
    while True:
        k=hp.eval("WAIT(-1)")
        if isinstance(k,(list,tuple)):
            if len(k)>=3 and int(k[0])==3:
                return -2,int(k[1]),int(k[2])
        elif isinstance(k,(int,float)) and k>=0:
            return int(k),0,0


def title(view,caption):
    box(0,0,320,240,BG)
    box(0,0,320,24,WHITE)
    text(8,3,"BC 微积分",INK,3,172)
    text(226,4,view,MUTED,2,90)
    text(8,28,caption,INK,3,305)


def settings():
    defaults=[list(t[2]) for t in TOOLS]
    try:
        with open("bcstate.txt","r") as f:
            data=f.read().splitlines()
        if len(data)!=len(TOOLS)+2 or data[0]!="BC1":
            return 0,defaults
        selected=int(data[1])
        if not 0<=selected<len(MENU):
            return 0,defaults
        for i,s in enumerate(data[2:]):
            fields=s.split("|")
            if len(fields)==len(defaults[i]) and all(0<len(v)<=640 for v in fields):
                defaults[i]=fields
        return selected,defaults
    except (OSError,ValueError):
        return 0,defaults


def save(selected,params):
    try:
        with open("bcstate.txt","w") as f:
            f.write("BC1\n"+str(selected)+"\n"+"\n".join("|".join(p) for p in params))
    except OSError:
        pass


KEYS={17:"x",18:"/",20:"^",21:"sin(",22:"cos(",23:"tan(",24:"ln(",25:"log(",
      26:"^2",27:"-",31:"e",32:"7",33:"8",34:"9",35:"/",37:"4",38:"5",
      39:"6",40:"*",42:"1",43:"2",44:"3",45:"-",47:"0",48:".",49:",",50:"+"}
PALETTE=("x","pi","(",")",",","sin(","cos(","tan(","exp(","ln(",
         "asin(","acos(","atan(","sqrt(","abs(","e","^","/","*","log(")


def editor(label,original,guide):
    s=original
    pos=len(s)
    fresh=True
    palette=-1
    shift=False
    while True:
        title("编辑参数",label)
        box(7,51,306,29,SELECT if fresh else WHITE)
        start=max(0,pos-32)
        sample=s[start:pos]+"|"+s[pos:pos+32-(pos-start)]
        text(11,57,sample,INK,2,299)
        for i,token in enumerate(PALETTE):
            x=5+(i%5)*62
            y=85+(i//5)*23
            box(x,y,59,21,SELECT if i==palette else WHITE)
            text(x+6,y+2,token,INK,2,52)
        text(8,180,guide,MUTED,1,307)
        text(8,197,"Menu 选符号    Enter 保存    Esc 取消",MUTED,1)
        for i,t in enumerate(("取消","清空","保存")):
            box(107*i,217,106,23,SELECT if i==2 else WHITE)
            text(107*i+33,220,t,INK)
        k,x,y=event()
        insert=None
        if k==-2:
            if y>=217:
                if x<107: return None
                if x>=214: return s
                s,pos,fresh="",0,False
            elif 85<=y<177 and 5<=x<315:
                idx=((y-85)//23)*5+(x-5)//62
                if 0<=idx<len(PALETTE): insert=PALETTE[idx]
        elif k==4:
            return None
        elif k==13:
            palette=0 if palette<0 else -1
        elif palette>=0 and k in (2,7,8,12):
            palette=(palette+{2:-5,7:-1,8:1,12:5}[k])%len(PALETTE)
        elif k==30:
            if palette<0: return s
            insert=PALETTE[palette]
            palette=-1
        elif k in (7,8):
            pos=max(0,min(len(s),pos+(-1 if k==7 else 1)))
            fresh=False
        elif k==19:
            if fresh: s,pos="",0
            elif pos: s,pos=s[:pos-1]+s[pos:],pos-1
            fresh=False
        elif k==41:
            shift=not shift
        elif k==28:
            head="" if fresh else s[:pos]
            insert=")" if head.count("(")>head.count(")") and head[-1:] not in ("(","+","-","*","/","^") else "("
        elif k in KEYS:
            insert=({21:"asin(",22:"acos(",23:"atan(",24:"exp(",26:"sqrt(",31:"pi"}.get(k,KEYS[k])
                    if shift else KEYS[k])
            shift=False
        if insert is not None:
            if fresh: s,pos="",0
            if len(s)+len(insert)<=640:
                s=s[:pos]+insert+s[pos:]
                pos+=len(insert)
            fresh=False


def tool_view(selected):
    title("工具","选择工具")
    first=min(max(0,selected-2),max(0,len(MENU)-6))
    for row in range(6):
        i=first+row
        y=52+row*24
        box(5,y,310,22,SELECT if i==selected else WHITE)
        if i==selected: box(5,y,3,22,TEAL)
        text(12,y+3,MENU[i][0],TEAL if i==selected else INK,2,296)
    text(8,201,MENU[selected][1],MUTED,2,304)
    text(8,222,"上下键选择，按 Num 或 Enter 打开",MUTED,1,304)
    return first


def result_view(tool,params,cursor,rows,error):
    title("参数与结果",TOOLS[tool][0])
    labels=TOOLS[tool][1]
    entries=list(zip(labels,params))+list(rows)
    first=max(0,min(cursor-2,len(entries)-8))
    for j,(key,val) in enumerate(entries[first:first+8]):
        i=first+j
        y=50+21*j
        editable=i<len(labels)
        box(5,y,310,20,SELECT if i==cursor else WHITE if editable else BG)
        text(9,y+2,key,INK if editable else TEAL,2,136)
        shown=str(val) if editable or isinstance(val,str) else fmt(val)
        text(146,y+2,shown,INK if editable else TEAL,2,164)
    tip="1 圆环  2 正方形  3 半圆  4 等腰直角三角形" if tool==7 else "上下键滚动，按 Enter 编辑。角度用弧度。"
    if error: tip=error
    text(6,222,tip,ORANGE if error else MUTED,1,309)
    return first,len(entries)


def graph(tool,data,variant):
    lines,hatch,marks,bounds,equal,labels=scene(tool,data,variant)
    title("图形",TOOLS[tool][0])
    left,top,w,h=43,52,262,150
    xmin,xmax,ymin,ymax=window(bounds,equal,w,h)
    def pixel(p):
        return (left+int((p[0]-xmin)*w/(xmax-xmin)),
                top+h-int((p[1]-ymin)*h/(ymax-ymin)))
    box(left,top,w+1,h+1,WHITE)
    for a,b,positive in hatch:
        x,y=pixel(a); xx,yy=pixel(b)
        line(x,y,xx,yy,POS if positive else NEG)
    if xmin<=0<=xmax:
        x,y=pixel((0,0)); line(x,top,x,top+h,LINE)
    if ymin<=0<=ymax:
        x,y=pixel((0,0)); line(left,y,left+w,y,LINE)
    for pts,col in lines:
        previous=None
        for p in pts:
            if p is None:
                previous=None
                continue
            point=pixel(p)
            if previous is not None:
                line(previous[0],previous[1],point[0],point[1],TEAL if col==0 else ORANGE)
            previous=point
    for i,p in enumerate(marks):
        x,y=pixel(p)
        box(x-2,y-2,5,5,ORANGE if tool!=3 or i else TEAL)
    def axis_label(v):
        s="%.3g"%v
        if "e" in s:
            a,b=s.split("e")
            s=a+"e"+str(int(b))
        return s
    text(1,51,axis_label(ymax),MUTED,1,42)
    text(1,188,axis_label(ymin),MUTED,1,42)
    text(left,204,axis_label(xmin),MUTED,1,100)
    text(238,204,axis_label(xmax),MUTED,1,76)
    text(7,222,labels[0],ORANGE if tool==2 else TEAL,2,144)
    text(153,222,("左右键切换估算方法" if tool==2 else labels[1]),MUTED if tool==2 else ORANGE,2,161)


def list_rows(names,selected):
    first=max(0,min(selected-2,len(names)-7))
    for i,name in enumerate(names[first:first+7]):
        y=52+i*23
        active=first+i==selected
        box(5,y,310,21,SELECT if active else WHITE)
        text(12,y+2,name,TEAL if active else INK,2,298)
    return first


def typeset(key,x,y):
    from bc_atlas import encoded
    raw=encoded(key)
    data=bytes([int(raw[i:i+2],16) for i in range(0,len(raw),2)])
    height=data[2]+256*data[3]
    pos=4
    for row in range(height):
        cursor=x
        count=data[pos]
        pos+=1
        for i in range(count):
            cursor+=data[pos]
            width=data[pos+1]
            gray=data[pos+2]
            pos+=3
            if width:
                box(cursor,y+row,width,1,gray*0x010101)
            cursor+=width


def display_exact(s,x,y):
    if s=="未定义":
        text(x,y,s,MUTED,2,82)
    else:
        typeset("@"+s,x,y)


def card_content(card):
    box(5,70,310,146,WHITE)
    typeset(card[0],11,72)


def book(page):
    from bc_ref import FORMULAS
    names=tuple(t[0] for t in FORMULAS)
    group,index,reading=0,0,page==2
    while True:
        name,source,cards=FORMULAS[group]
        if reading:
            title("%d / %d"%(index+1,len(cards)),cards[index][0])
            text(10,53,name+"  ·  原书 "+source+" 页",TEAL,1,306)
            card_content(cards[index])
            text(8,222,"左键上一张，右键下一张，Num 返回目录",MUTED,1)
        else:
            title("目录","BC 公式表")
            first=list_rows(names,group)
            text(8,222,"上下选主题，按 Enter 或 Plot 阅读",MUTED,1)
        k,x,y=event()
        if k in (0,1,5,10): return k
        if reading:
            if k in (4,11) or (k==-2 and y<48):
                reading=False
            elif k in (2,7,8,12) or (k==-2 and y>=70):
                step=-1 if k in (2,7) or (k==-2 and x<160) else 1
                index+=step
                if index<0:
                    group=(group-1)%len(names)
                    index=len(FORMULAS[group][2])-1
                elif index>=len(cards):
                    group=(group+1)%len(names)
                    index=0
        else:
            if k==4: return 1
            if k in (2,12):
                group=(group+(-1 if k==2 else 1))%len(names)
                index=0
            elif k in (6,30) or (k==-2 and 52<=y<213):
                if k==-2: group=min(len(names)-1,first+(y-52)//23)
                index,reading=0,True


def unit_circle(degree,rad,values):
    import math
    title("单位圆",str(degree)+"°  =")
    display_exact(rad,84,25)
    cx,cy,r=100,131,68
    px,py=cx+r,cy
    for i in range(1,73):
        a=i*math.pi/36
        xx,yy=cx+round(r*math.cos(a)),cy-round(r*math.sin(a))
        line(px,py,xx,yy,TEAL)
        px,py=xx,yy
    line(cx-r-8,cy,cx+r+8,cy,LINE)
    line(cx,cy-r-8,cx,cy+r+8,LINE)
    a=degree*math.pi/180
    xx,yy=cx+round(r*math.cos(a)),cy-round(r*math.sin(a))
    line(xx,cy,xx,yy,LINE)
    line(cx,cy,xx,yy,ORANGE)
    box(xx-2,yy-2,5,5,ORANGE)
    text(187,80,"横坐标 cos",MUTED,2,126)
    display_exact(values[1],187,98)
    text(187,142,"纵坐标 sin",MUTED,2,126)
    display_exact(values[0],187,160)


def quick(page):
    from bc_ref import ANGLES,QUICK_CARDS,QUICK_NAMES,angle_values
    group,index,angle=0,0,1
    plotting,choosing=page==2,False
    while True:
        if choosing:
            title("分类","特殊值速查")
            first=list_rows(QUICK_NAMES,group)
            text(8,222,"上下选类别，按 Enter 查看",MUTED,1)
        elif group==0:
            degree,rad,_=ANGLES[angle]
            values=angle_values(angle)
            if plotting: unit_circle(degree,rad,values)
            else:
                title("三角函数",str(degree)+"°  =")
                display_exact(rad,84,25)
                for i,label in enumerate(("sin","cos","tan","csc","sec","cot")):
                    x=8+(i//3)*155
                    y=63+(i%3)*45
                    box(x,y,149,38,WHITE)
                    text(x+7,y+9,label,MUTED,2,38)
                    display_exact(values[i],x+46,y+3)
            text(8,222,"左右换角   Menu 换类   "+("Num 查数值" if plotting else "Plot 看单位圆"),MUTED,1)
        else:
            cards=QUICK_CARDS[group]
            title("%d / %d"%(index+1,len(cards)),cards[index][0])
            text(10,53,QUICK_NAMES[group],TEAL,2,304)
            card_content(cards[index])
            text(8,222,"左右翻阅   Menu 换类   Plot 看单位圆",MUTED,1)
        k,x,y=event()
        if k in (0,1,5,10): return k
        if choosing:
            if k in (4,13):
                choosing=False
            elif k in (2,12):
                group=(group+(-1 if k==2 else 1))%len(QUICK_NAMES)
                index=0
            elif k in (11,30,6) or (k==-2 and 52<=y<52+len(QUICK_NAMES)*23):
                if k==-2: group=(y-52)//23
                index,choosing,plotting=0,False,k==6 and group==0
        elif k==4:
            return 1
        elif k==13 or (k==-2 and y<48):
            choosing=True
        elif k==6:
            group,plotting=0,True
        elif k==11:
            plotting=False
        elif k in (7,8,2,12) or (k==-2 and 50<=y<215):
            step=-1 if k in (2,7) or (k==-2 and x<160) else 1
            if group==0: angle=(angle+step)%len(ANGLES)
            else: index=(index+step)%len(QUICK_CARDS[group])


def run(page=0):
    selected,params=settings()
    cursor,variant=0,2
    cache=None
    while True:
        if page==0:
            first=tool_view(selected)
        elif selected>=len(TOOLS):
            target=book(page) if selected==len(TOOLS) else quick(page)
            if target!=1:
                save(selected,params)
                return
            page,cursor=0,0
            continue
        else:
            if cache is None:
                try:
                    rows,data=solve(selected,params[selected])
                    cache=(rows,data,"")
                except (ValueError,ArithmeticError,TypeError) as e:
                    cache=([],None,str(e))
            rows,data,error=cache
            if page==1:
                first,count=result_view(selected,params[selected],cursor,rows,error)
            elif data is None:
                title("图形",TOOLS[selected][0])
                text(8,85,error,ORANGE,2,306)
                text(8,110,"按 Num 返回并修改参数。",MUTED)
            else:
                try:
                    graph(selected,data,variant)
                except (ValueError,ArithmeticError) as e:
                    title("图形",TOOLS[selected][0])
                    text(8,84,str(e),ORANGE)
        k,x,y=event()
        if k in (4,0,5,10):
            save(selected,params)
            return
        if k in (1,11,6):
            page={1:0,11:1,6:2}[k]
            cursor=0
            continue
        if page==0:
            if k in (2,12):
                selected=(selected+(-1 if k==2 else 1))%len(MENU)
                cache,cursor=None,0
            elif k==30 or (k==-2 and 52<=y<196):
                if k==-2: selected=first+min(5,(y-52)//24)
                cache,cursor,page=None,0,1
                save(selected,params)
        elif page==1:
            if k in (2,12):
                cursor=max(0,min(count-1,cursor+(-1 if k==2 else 1)))
            else:
                if k==-2 and 50<=y<218:
                    cursor=min(count-1,first+(y-50)//21)
                    k=30
                if k==30 and cursor<len(params[selected]):
                    guide="各项用英文逗号分隔，横坐标递增。" if selected==2 else "X、T、theta 都表示自变量。角度用弧度。"
                    if selected==7 and cursor==0: guide="1 圆环  2 正方形  3 半圆  4 等腰直角三角形"
                    s=editor(TOOLS[selected][1][cursor],params[selected][cursor],guide)
                    if s is not None:
                        params[selected][cursor]=s.strip()
                        cache=None
                        save(selected,params)
        elif selected==2 and (k in (7,8) or (k==-2 and 218<=y<240)):
            variant=(variant+(-1 if k==7 else 1))%3
