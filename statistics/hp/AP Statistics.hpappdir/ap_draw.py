import hpprime as hp

from ap_data import CAPTION

INK=0x181818

TEAL=0x303030

ORANGE=0x585858

BG=0xF1F1F1

WHITE=0xFFFFFF

MUTED=0x575757

LINE=0xB5B5B5

SELECT=0xE4E4E4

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
    text(8,3,CAPTION,INK,3,172)
    text(226,4,view,MUTED,2,90)
    text(8,28,caption,INK,3,305)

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
