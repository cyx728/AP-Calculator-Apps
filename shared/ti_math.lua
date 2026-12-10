-- Numeric primitives for the document's Lua VM. No Home variables are modified.
local M=math
local sqrt,exp,ln,abs,small=M.sqrt,M.exp,M.log,M.abs,M.min
local function log10(x) return ln(x)/ln(10) end
local function whole(x) return x==M.floor(x) end
local function total(a) local s=0; for _,v in ipairs(a) do s=s+v end;return s end
local function count(a) return #a end
local function avg(a) return total(a)/#a end
local function minval(a) local v=a[1];for _,x in ipairs(a) do v=M.min(v,x) end;return v end
local function maxval(a) local v=a[1];for _,x in ipairs(a) do v=M.max(v,x) end;return v end
local function counts(a) for _,v in ipairs(a) do if not whole(v) then return false end end;return true end
local function sd(a) local m,s=avg(a),0;for _,v in ipairs(a) do s=s+(v-m)^2 end;return sqrt(s/(#a-1)) end
local function med(a) local t={};for i,v in ipairs(a) do t[i]=v end;table.sort(t);return (t[M.floor((#t+1)/2)]+t[M.floor(#t/2)+1])/2 end
local function diffs(a,b) local d={};for i,v in ipairs(a) do d[i]=v-b[i] end;return d end
local function corr(x,y) local a,b,s=avg(x),avg(y),0;for i,v in ipairs(x) do s=s+(v-a)*(y[i]-b) end;return s/((#x-1)*sd(x)*sd(y)) end
local function slopeerr(x,y,a,b) local s,u,m=0,0,avg(x);for i,v in ipairs(x) do s=s+(y[i]-a-b*v)^2;u=u+(v-m)^2 end;return sqrt(s/(#x-2)/u) end
local function chisum(o,e) local s=0;for i,v in ipairs(o) do s=s+(v-e[i])^2/e[i] end;return s end
local function ncdf(x)
    if x==0 then return .5 end
    local z=abs(x)/sqrt(2);local t=1/(1+.3275911*z)
    local p=(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t
    local q=.5*p*exp(-z*z);return x<0 and q or 1-q
end
local function qtile(p,cdf)
    if p==.5 then return 0 end
    if p<.5 then return -qtile(1-p,cdf) end
    local a,b=0,1
    while cdf(b)<p and b<1e15 do b=b*2 end
    for i=1,53 do local t=(a+b)/2;if cdf(t)<p then a=t else b=t end end
    return (a+b)/2
end
local function zinv(p) return qtile(p,ncdf) end
local co={676.5203681218851,-1259.1392167224028,771.3234287776531,-176.6150291621406,12.507343278686905,-.13857109526572012,9.984369578019572e-6,1.5056327351493116e-7}
local function lg(x)
    if x<.5 then return ln(M.pi)-ln(M.sin(M.pi*x))-lg(1-x) end
    local z,a=x-1,.99999999999980993
    for i,c in ipairs(co) do a=a+c/(z+i) end
    local t=z+7.5;return .9189385332046727+(z+.5)*ln(t)-t+ln(a)
end
local function nz(x) return abs(x)>1e-30 and x or 1e-30 end
local function bfrac(a,b,x)
    local c,d=1,1/nz(1-(a+b)*x/(a+1));local h=d
    for j=1,200 do
        local delta
        for _,aa in ipairs({j*(b-j)*x/((a+2*j-1)*(a+2*j)),-(a+j)*(a+b+j)*x/((a+2*j)*(a+2*j+1))}) do
            d=1/nz(1+aa*d);c=nz(1+aa/c);delta=c*d;h=h*delta
        end
        if abs(delta-1)<2e-13 then return h end
    end
    error("分布未收敛")
end
local function ibeta(a,b,x)
    if x<=0 then return 0 elseif x>=1 then return 1 end
    local f=exp(lg(a+b)-lg(a)-lg(b)+a*ln(x)+b*ln(1-x))
    if x<(a+1)/(a+b+2) then return f*bfrac(a,b,x)/a end
    return 1-f*bfrac(b,a,1-x)/b
end
local function tcdf(t,df)
    if t==0 then return .5 end
    local q=.5*ibeta(df/2,.5,df/(df+t*t));return t<0 and q or 1-q
end
local function tinv(p,df) return qtile(p,function(x)return tcdf(x,df)end) end
local function chitail(v,df)
    if v==0 then return 1 end
    local a,x=df/2,v/2;local scale=exp(-x+a*ln(x)-lg(a))
    if x<a+1 then
        local d=1/a;local s=d
        for j=1,500 do d=d*x/(a+j);s=s+d;if abs(d)<1e-13*abs(s) then return M.max(0,1-scale*s) end end
    else
        local b=x+1-a;local c,d=1e30,1/nz(b);local h=d
        for i=1,500 do
            local an=-i*(i-a);b=b+2;d=1/nz(an*d+b);c=nz(b+an/c);local delta=c*d;h=h*delta
            if abs(delta-1)<1e-13 then return scale*h end
        end
    end
    error("分布未收敛")
end
local function binpdf(n,p,k)
    if p==0 then return k==0 and 1 or 0 elseif p==1 then return k==n and 1 or 0 end
    return exp(lg(n+1)-lg(k+1)-lg(n-k+1)+k*ln(p)+(n-k)*ln(1-p))
end
local function bincdf(n,p,k) local s=0;for j=0,k do s=s+binpdf(n,p,j) end;return M.min(1,s) end
local function finite(v) if type(v)~="number" or v~=v or abs(v)>=1e100 then error("函数值无定义") end;return v end

-- A small expression parser. It compiles user input to a numeric closure once.
local names={sin=M.sin,cos=M.cos,tan=M.tan,asin=M.asin,acos=M.acos,atan=M.atan,
             arcsin=M.asin,arccos=M.acos,arctan=M.atan,sqrt=sqrt,abs=abs,ln=ln,log=log10,exp=exp}
local function parse(s,constant)
    s=s:lower():gsub("%s",""):gsub("π","pi"):gsub("θ","x"):gsub("−","-"):gsub("×","*"):gsub("÷","/"):gsub("√","sqrt")
    assert(#s>0 and #s<=200)
    local p=1
    local function peek() return s:sub(p,p) end
    local expr
    local function atom()
        local c=peek();local tail=s:sub(p)
        if c=="+" or c=="-" then p=p+1;local f=expr(3);return function(x)return c=="-" and -f(x) or f(x) end end
        if c=="(" then p=p+1;local f=expr(0);assert(peek()==")");p=p+1;return f end
        local num=tail:match("^%d*%.?%d+[eE][%+%-]?%d+") or tail:match("^%d+%.?%d*") or tail:match("^%.%d+")
        if num then local v=assert(tonumber(num));p=p+#num;return function()return v end end
        local id=assert(tail:match("^%a+"));p=p+#id
        if id=="x" or id=="t" or id=="theta" then assert(not constant);return function(x)return x end end
        if id=="pi" then return function()return M.pi end end
        if id=="e" then return function()return exp(1) end end
        local fn=assert(names[id]);assert(peek()=="(");local arg=atom();return function(x)return fn(arg(x)) end
    end
    local ops={["+"]=function(a,b)return a+b end,["-"]=function(a,b)return a-b end,["*"]=function(a,b)return a*b end,["/"]=function(a,b)return a/b end,["^"]=function(a,b)return a^b end}
    function expr(limit)
        local f=atom()
        while true do
            local c=peek();local impl=c~="" and (c=="(" or c:match("[%a%d%.]"))
            local prec=({["+"]=1,["-"]=1,["*"]=2,["/"]=2,["^"]=4})[c] or (impl and 2 or -1)
            if prec<limit then break end
            if impl then c="*" else p=p+1 end
            local left,right,op=f,expr(prec+(c=="^" and 0 or 1)),ops[c]
            f=function(x)return op(left(x),right(x)) end
        end
        return f
    end
    local f=expr(0);assert(p>#s);return function(x)return finite(f(x)) end
end
local function num(s)return parse(s,true)(0)end
local function csv(s)
    assert(not s:match("^%s*,") and not s:match(",%s*$") and not s:match(",%s*,"))
    local a={};for item in s:gmatch("[^,]+") do a[#a+1]=num(item) end
    assert(#a>=1 and #a<=200);return a
end
