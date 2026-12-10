"""Offline numeric primitives for the shared Statistics and Chemistry definitions."""
import math

def ncdf(x):
    if x==0: return .5
    z=abs(x)/math.sqrt(2)
    t=1/(1+.3275911*z)
    p=(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t
    q=.5*p*math.exp(-z*z)
    return q if x<0 else 1-q

def quantile(p,cdf):
    if not 0<p<1: raise ValueError("概率须在 0 与 1 之间")
    if p==.5: return 0
    if p<.5: return -quantile(1-p,cdf)
    lo,hi=0.,1.
    while cdf(hi)<p and hi<1e15: hi*=2
    for _ in range(53):
        mid=(lo+hi)/2
        if cdf(mid)<p: lo=mid
        else: hi=mid
    return (lo+hi)/2

def lg(x):
    co=(676.5203681218851,-1259.1392167224028,771.3234287776531,-176.6150291621406,
        12.507343278686905,-.13857109526572012,9.984369578019572e-6,1.5056327351493116e-7)
    if x<.5: return math.log(math.pi)-math.log(math.sin(math.pi*x))-lg(1-x)
    z=x-1
    a=.99999999999980993
    for i,c in enumerate(co): a+=c/(z+i+1)
    t=z+7.5
    return .9189385332046727+(z+.5)*math.log(t)-t+math.log(a)

def floor_small(x):
    return x if abs(x)>1e-30 else 1e-30

def betacf(a,b,x):
    c,d=1.,1/floor_small(1-(a+b)*x/(a+1))
    h=d
    for m in range(1,201):
        for aa in (m*(b-m)*x/((a+2*m-1)*(a+2*m)),
                   -(a+m)*(a+b+m)*x/((a+2*m)*(a+2*m+1))):
            d=1/floor_small(1+aa*d)
            c=floor_small(1+aa/c)
            delta=c*d
            h*=delta
        if abs(delta-1)<2e-13: return h
    raise ValueError("分布数值未收敛")

def ibeta(a,b,x):
    if x<=0: return 0.
    if x>=1: return 1.
    front=math.exp(lg(a+b)-lg(a)-lg(b)+a*math.log(x)+b*math.log(1-x))
    if x<(a+1)/(a+b+2): return front*betacf(a,b,x)/a
    return 1-front*betacf(b,a,1-x)/b

def tcdf(t,df):
    if t==0: return .5
    q=.5*ibeta(df/2,.5,df/(df+t*t))
    return q if t<0 else 1-q

def chitail(v,df):
    if v==0: return 1.
    a,x=df/2,v/2
    scale=math.exp(-x+a*math.log(x)-lg(a))
    if x<a+1:
        d=1/a
        s=d
        for i in range(1,501):
            d*=x/(a+i)
            s+=d
            if abs(d)<1e-13*abs(s): return max(0,1-scale*s)
    else:
        b=x+1-a
        c,d=1e30,1/floor_small(b)
        h=d
        for i in range(1,501):
            an=-i*(i-a)
            b+=2
            d=1/floor_small(an*d+b)
            c=floor_small(b+an/c)
            delta=c*d
            h*=delta
            if abs(delta-1)<1e-13: return scale*h
    raise ValueError("分布数值未收敛")

def binpdf(n,p,k):
    if p==0: return 1 if k==0 else 0
    if p==1: return 1 if k==n else 0
    return math.exp(lg(n+1)-lg(k+1)-lg(n-k+1)+k*math.log(p)+(n-k)*math.log(1-p))

def avg(x): return sum(x)/len(x)
def sd(x):
    m=avg(x)
    return math.sqrt(sum((v-m)**2 for v in x)/(len(x)-1))
def median(x):
    v=sorted(x)
    return (v[len(v)//2]+v[(len(v)-1)//2])/2
def corr(x,y):
    u,v=avg(x),avg(y)
    return sum((a-u)*(b-v) for a,b in zip(x,y))/((len(x)-1)*sd(x)*sd(y))
def slopeerr(x,y,a,b):
    u=avg(x)
    return math.sqrt(sum((v-a-b*t)**2 for t,v in zip(x,y))/(len(x)-2)/sum((t-u)**2 for t in x))

FUNCTIONS={"sqrt":math.sqrt,"exp":math.exp,"ln":math.log,"log10":math.log10,"abs":abs,"small":min,
           "ncdf":ncdf,"zinv":lambda p:quantile(p,ncdf),"tcdf":tcdf,
           "tinv":lambda p,d:quantile(p,lambda t:tcdf(t,d)),"chitail":chitail,"binpdf":binpdf,
           "bincdf":lambda n,p,k:min(1.,sum(binpdf(n,p,j) for j in range(int(k)+1))),
           "whole":lambda x:x==int(x),"counts":lambda l:all(x==int(x) for x in l),
           "count":len,"total":sum,"avg":avg,"sd":sd,"med":median,"minval":min,"maxval":max,
           "diffs":lambda a,b:[u-v for u,v in zip(a,b)],"corr":corr,"slopeerr":slopeerr,
           "chisum":lambda o,e:sum((a-b)**2/b for a,b in zip(o,e))}

def parse_value(text):
    # Only literal numbers and simple fractions are accepted in scalar data fields.
    parts=text.strip().split("/")
    if len(parts)>2 or not parts[0]: raise ValueError("请填写数值")
    v=float(parts[0])
    if len(parts)==2: v/=float(parts[1])
    if not -1e100<v<1e100: raise ValueError("数值超出范围")
    return v

def solve(spec,inputs):
    env=FUNCTIONS.copy()
    try:
        for (key,_,__,kind),s in zip(spec[1],inputs):
            if kind=="list":
                seq=[parse_value(v) for v in s.split(",")]
                if not 1<=len(seq)<=200: raise ValueError("每列可输入 1 至 200 项")
                env[key]=seq
            else: env[key]=parse_value(s)
        def calc(expr): return eval(expr.replace("^","**"),env)
        for check in spec[2]:
            if not calc(check): raise ValueError("请检查样本、范围或单位")
        for name,expression in spec[3]: env[name]=calc(expression)
        results=[(label,calc(expr)) for label,expr in spec[4]]
        if any(not -1e100<v<1e100 for _,v in results): raise ValueError("数值超出范围")
        return results,env
    except (ValueError,TypeError,ArithmeticError):
        raise ValueError("输入超出计算条件，请检查数据")
