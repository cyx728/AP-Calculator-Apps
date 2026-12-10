local function integ(f,a,b)
    if a==b then return 0 end
    if b<a then return -integ(f,b,a) end
    local calls=0
    local function rec(l,h,u,v,w,old,tol,depth)
        local m=(l+h)/2;local q,r=f((l+m)/2),f((m+h)/2)
        local s=(m-l)*(u+4*q+v)/6;local t=(h-m)*(v+4*r+w)/6
        local e=s+t-old;calls=calls+2
        if abs(e)<=15*tol then return s+t+e/15 end
        assert(depth>0 and calls<12000,"积分未收敛")
        return rec(l,m,u,q,v,s,tol/2,depth-1)+rec(m,h,v,r,w,t,tol/2,depth-1)
    end
    local out=0
    for i=0,11 do
        local l,h=a+(b-a)*i/12,a+(b-a)*(i+1)/12
        local u,v,w=f(l),f((l+h)/2),f(h);local s=(h-l)*(u+4*v+w)/6
        out=out+rec(l,h,u,v,w,s,2e-8/12+1e-8*abs(s),18)
    end
    return finite(out)
end
local function deriv(f,x)
    local h=.0002*M.max(1,abs(x));local z=f(x)
    local l,r=(z-f(x-h))/h,(f(x+h)-z)/h
    local ll,rr=(z-f(x-h/2))/(h/2),(f(x+h/2)-z)/(h/2)
    assert(abs(2*ll-l-2*rr+r)<=.00015*M.max(1,abs(2*ll-l),abs(2*rr-r)),"无稳定双侧导数")
    return (4*(ll+rr)-l-r)/6
end
local function attempt(f,x) local ok,v=pcall(f,x);if ok then return v end end
local function turns(f,l,r,sgn)
    for i=1,48 do local a,b=(2*l+r)/3,(l+2*r)/3
        if sgn*f(a)<sgn*f(b) then r=b else l=a end
    end
    return (l+r)/2
end
local function intersections(f,a,b)
    local hits,xs,ys={},{},{}
    local function keep(x) for _,v in ipairs(hits) do if abs(v-x)<2e-7*M.max(1,b-a) then return end end;hits[#hits+1]=x end
    for i=0,160 do xs[i]=a+(b-a)*i/160;ys[i]=attempt(f,xs[i]) end
    for i=0,160 do
        local v=ys[i]
        if v then
            if v==0 then
                if i>0 and ys[i-1]==0 and f((xs[i-1]+xs[i])/2)==0 then error("曲线重合，请缩小区间") end
                keep(xs[i])
            end
            if (i==0 or i==160) and abs(v)<1e-10*abs(ys[i==0 and 1 or 159] or 0) then keep(xs[i]) end
            if i>0 and ys[i-1] and ys[i-1]*v<0 then
                local l,r,yl=xs[i-1],xs[i],ys[i-1];local ref=M.max(1e-12,M.min(abs(yl),abs(v)))
                for j=1,55 do local m=(l+r)/2; local y=attempt(f,m);if not y then break end
                    if abs(y)<=1e-8*ref then keep(m);break end
                    if yl*y<=0 then r=m else l,yl=m,y end
                end
            elseif i>0 and i<160 and ys[i-1] and ys[i+1] and ys[i-1]*ys[i+1]>0 and
                abs(v)<abs(ys[i-1]) and abs(v)<=abs(ys[i+1]) then
                local ok,m=pcall(turns,function(x)return abs(f(x))end,xs[i-1],xs[i+1],1)
                if ok and abs(f(m))<1e-9*M.max(1e-12,M.min(abs(ys[i-1]),abs(ys[i+1]))) then keep(m) end
            end
        end
    end
    table.sort(hits);return hits
end
local function calculus(id,params,variant)
    local out={};local graph={lines={},fills={},marks={},equal=false}
    local a,b,f,g,section,curve
    local function add(label,v) out[#out+1]={label,v or "未定义"} end
    local function param(i) return num(params[i]) end
    if id==3 then
        local xs,ys=csv(params[1]),csv(params[2]);assert(#xs==#ys and #xs>=2 and #xs<=60)
        local l,r=0,0;local pts={}
        for i,x in ipairs(xs) do
            pts[i]={x,ys[i]};graph.marks[i]=pts[i]
            if i>1 then local h=x-xs[i-1];assert(h>0);l=l+h*ys[i-1];r=r+h*ys[i]
                local u,v=ys[i-1],ys[i];if variant==1 then v=u elseif variant==2 then u=v end
                graph.lines[#graph.lines+1]={{xs[i-1],0},{xs[i-1],u},{x,v},{x,0}}
            end
        end
        graph.lines[#graph.lines+1]=pts
        local w=xs[#xs]-xs[1];add("左端和",l);add("右端和",r);add("梯形估算",(l+r)/2)
        add("左端平均值",l/w);add("右端平均值",r/w);add("梯形平均值",(l+r)/(2*w));add("两端点割线斜率",(ys[#ys]-ys[1])/w)
        graph.legend=({"左端矩形","右端矩形","梯形"})[variant];return out,graph
    elseif id==2 then
        f,a,b=parse(params[1]),param(2),param(3)
        local value=integ(f,a,b);add("带符号积分",value);add("函数平均值",a~=b and value/(b-a));add("最终量",param(4)+value)
    elseif id==6 then
        f=parse(params[1]);local x,w=param(2),param(3);assert(w>0)
        local y,m=f(x),deriv(f,x);a,b=x-w,x+w;g=function(t)return y+m*(t-x)end
        add("函数值",y);add("切线斜率",m);add("纵截距",y-m*x);graph.marks={{x,y}}
    elseif id==9 then
        f,a,b=parse(params[1]),param(2),param(3);local c=param(4);assert(b>a and c>=a and c<=b)
        local r,d=f(c),deriv(f,c);local co,si=M.cos(c),M.sin(c);local dx,dy=d*co-r*si,d*si+r*co
        add("弧长",integ(function(t)return sqrt(f(t)^2+deriv(f,t)^2)end,a,b));add("半径变化率",d)
        add("切线斜率",abs(dx)>1e-11*M.max(1,abs(dy)) and dy/dx);add("横坐标",r*co);add("纵坐标",r*si)
        graph.marks={{r*co,r*si}}
    elseif id==10 then
        f,a,b=parse(params[1]),param(2),param(3);assert(b>a)
        local pts={a,b};local h=(b-a)/120
        for i=1,119 do local x=a+i*h;local l,m,r=f(x-h),f(x),f(x+h)
            if m>l and m>=r then pts[#pts+1]=turns(f,x-h,x+h,-1) elseif m<l and m<=r then pts[#pts+1]=turns(f,x-h,x+h,1) end
        end
        local mn,mx=pts[1],pts[1];for _,x in ipairs(pts) do if f(x)<f(mn) then mn=x end;if f(x)>f(mx) then mx=x end end
        add("最大值",f(mx));add("对应的 x",mx);add("最小值",f(mn));add("对应的 x",mn);add("左端点函数值",f(a));add("右端点函数值",f(b))
        graph.marks={{mn,f(mn)},{mx,f(mx)}}
    else
        local k=id==8 and 1 or 0
        f,g,a,b=parse(params[1+k]),parse(params[2+k]),param(3+k),param(4+k)
        assert(id==4 or b>a)
        if id==1 then
            local function band(t) local u,v=f(t),g(t);assert(v>=0 and (v==0 or u>=0));return M.max(0,u^2-v^2)/2 end
            add("极坐标面积",integ(band,a,b));add("角度跨度",b-a)
        elseif id==4 then
            local x,y=param(5),param(6);local function speed(t)return sqrt(f(t)^2+g(t)^2)end
            add("总路程",abs(integ(speed,a,b)));add("终点 x",x+integ(f,a,b));add("终点 y",y+integ(g,a,b));add("终点速率",speed(b))
            add("终点切线斜率",f(b)~=0 and g(b)/f(b));add("终点加速度 ax",attempt(function(t)return deriv(f,t)end,b));add("终点加速度 ay",attempt(function(t)return deriv(g,t)end,b))
            curve={{x,y}};local h=(b-a)/96
            for i=1,96 do local l=a+(i-1)*h;local m=l+h/2;local e=l+h
                x=x+h*(f(l)+4*f(m)+f(e))/6;y=y+h*(g(l)+4*g(m)+g(e))/6;curve[#curve+1]={x,y}
            end
            graph.lines={curve};graph.marks={curve[1],curve[#curve]};graph.equal=true;graph.legend="粒子轨迹与起止位置";return out,graph
        elseif id==5 then
            local hits=intersections(function(t)return f(t)-g(t)end,a,b);add("找到的交点数",#hits)
            for i,x in ipairs(hits) do add("x"..i,x);graph.marks[i]={x,f(x)} end
        elseif id==7 then
            add("几何面积",integ(function(t)return abs(f(t)-g(t))end,a,b));add("带符号积分",integ(function(t)return f(t)-g(t)end,a,b))
        elseif id==8 then
            local shape=param(1);assert(whole(shape) and shape>=1 and shape<=4)
            section=function(t)local u,v=f(t),g(t);if shape==1 then assert(u>=v and v>=0);return M.pi*(u^2-v^2) end
                return (u-v)^2*({0,1,M.pi/8,.5})[shape] end
            add("体积",integ(section,a,b));add("中点截面积",section((a+b)/2))
        end
    end
    local p,q={},{}
    for i=0,100 do
        local t=a+(b-a)*i/100
        if id==1 or id==9 then
            local r=f(t);local co,si=M.cos(t),M.sin(t);p[#p+1]={r*co,r*si}
            if id==1 then local r2=g(t);q[#q+1]={r2*co,r2*si};if r2==0 or r>=r2 then graph.fills[#graph.fills+1]={q[#q],p[#p]} end end
        else
            local u=attempt(section or f,t);local v=g and attempt(g,t) or 0
            p[#p+1]=u and {t,u} or false
            if g and not section then q[#q+1]=v and {t,v} or false end
            if u and (id==2 or id==7 or id==8) and v then graph.fills[#graph.fills+1]={{t,id==7 and v or 0},{t,u}} end
        end
    end
    graph.lines={p,q};graph.equal=id==1 or id==9
    graph.legend=({"外半径与内半径","带符号积分","","","函数与交点","函数与切线","曲线间面积","截面积与体积","极曲线与指定点","闭区间最值"})[id]
    return out,graph
end
