-- Native TI-Nspire document interface. Coordinates below use a handheld-size canvas.
local win=platform.window
local view,sel,cur,variant="tools",1,1,3
local group,card,angle,z,scroll,qgroup=1,1,2,1,0,1
local raw,editing,editpos,fresh={},nil,0,false
local rows,graph,env,err=nil,nil,nil,nil
local menu={}
for i,s in ipairs(SPECS) do
    menu[i]=s[1];raw[i]={};for j,f in ipairs(s[2]) do raw[i][j]=f[3] end
end
if SUBJECT=="calculus" then menu[#menu+1]="BC 公式表";menu[#menu+1]="特殊值速查"
else if SUBJECT=="chemistry" then menu[#menu+1]="元素周期表" end;menu[#menu+1]="解题模板" end
local function invalidate() win:invalidate() end
local function clear() rows,graph,env,err=nil,nil,nil,nil;cur=1 end
local function openview(v)
    editing=nil
    if v=="tools" then view=v
    elseif sel<=#SPECS then view=v;cur=1
    elseif menu[sel]=="BC 公式表" then view=(v=="plot" and "card" or "book")
    elseif menu[sel]=="特殊值速查" then view=(v=="plot" and "circle" or "quick")
    elseif menu[sel]=="元素周期表" then view=(v=="plot" and "element" or "periodic");scroll=0
    else view="templates";scroll=0 end
    invalidate()
end
local function evaluate()
    if rows or err then return end
    local ok,a,b=pcall(function()
        if SUBJECT=="calculus" then return calculus(sel,raw[sel],variant) end
        return SOLVERS[sel](raw[sel])
    end)
    if ok then rows=a;if SUBJECT=="calculus" then graph=b else env=b end
    else err="请检查表达式、数据范围或计算条件" end
end
local function othergraph()
    local g={lines={{}},marks={},fills={},legend=""}
    local pts=g.lines[1]
    if SUBJECT=="chemistry" then
        local fi,oi=AXES[sel][1],AXES[sel][2];local mid=num(raw[sel][fi])
        local a,b=M.min(mid*.5,mid*1.5),M.max(mid*.5,mid*1.5);if a==b then a,b=-1,1 end
        local values={};for j,v in ipairs(raw[sel]) do values[j]=v end
        for k=0,32 do local x=a+(b-a)*k/32;values[fi]=tostring(x)
            local ok,r=pcall(SOLVERS[sel],values);if ok then pts[#pts+1]={x,r[oi][2]} end end
        g.legend=SPECS[sel][2][fi][2].." → "..rows[oi][1]
    elseif sel==6 then
        g.lines[2]={};for i,v in ipairs(env.o) do pts[i]={i,v};g.lines[2][i]={i,env.e[i]} end;g.legend="观察频数与期望频数"
    elseif sel==7 then
        for i,v in ipairs(env.x) do g.marks[i]={v,env.y[i]} end
        for _,v in ipairs({minval(env.x),maxval(env.x)}) do pts[#pts+1]={v,env.a+env.b*v} end;g.legend="样本点与最小二乘回归直线"
    elseif sel==9 then
        for k=0,env.n,M.max(1,M.floor((env.n+99)/100)) do g.marks[#g.marks+1]={k,binpdf(env.n,env.p,k)} end;g.legend="成功次数与概率质量"
    elseif sel==10 then
        local freq={};for _,v in ipairs(env.x) do freq[v]=(freq[v] or 0)+1 end
        for v,n in pairs(freq) do g.marks[#g.marks+1]={v,n} end;g.legend="数值与出现频数"
    else
        local function density(x) return env.df and (1+x*x/env.df)^(-(env.df+1)/2) or exp(-x*x/2) end
        for i=0,64 do local x=-4+i/8;pts[i+1]={x,density(x)} end
        local marks=sel==8 and {(env.a-env.mu)/env.s,(env.b-env.mu)/env.s} or {env.t or env.z or 0}
        for _,x in ipairs(marks) do if x>=-4 and x<=4 then g.marks[#g.marks+1]={x,density(x)} end end
        g.legend="横轴为标准分，纵轴为相对密度"
    end
    return g
end
local gc,scale,ox,oy
local fnt={}
local function px(x)return M.floor(x*scale+.5) end
local function color(g)gc:setColorRGB(g,g,g)end
local function box(x,y,w,h,g)color(g);gc:fillRect(ox+px(x),oy+px(y),M.max(1,px(w)),M.max(1,px(h)))end
local function line(x,y,u,v,g)color(g);gc:drawLine(ox+px(x),oy+px(y),ox+px(u),oy+px(v))end
local function txt(x,y,s,g,size)
    color(g or 32);local n=M.max(6,M.min(160,px(size or 10)))
    gc:setFont("sansserif","r",n);gc:drawString(tostring(s or ""),ox+px(x),oy+px(y),"top")
end
local function title(s) txt(8,26,s,23,12) end
local function hint(s) txt(7,214,s,86,8) end
local function firstrow(i,n,cap)return M.max(1,M.min(i-2,n-cap+1))end
local function list(names,i)
    local first=firstrow(i,#names,7)
    for j=first,M.min(first+6,#names) do local y=49+(j-first)*22
        box(6,y,308,20,255);if j==i then box(6,y,3,20,45) end;txt(13,y+2,names[j],32,10)
    end
    return first
end
local function namesof(data) local n={};for i,v in ipairs(data) do n[i]=v[1] end;return n end
local function fmt(x)return type(x)=="number" and string.format("%.8g",x) or tostring(x)end
local function drawgraph(g)
    local xmin,xmax,ymin,ymax=M.huge,-M.huge,M.huge,-M.huge
    local function add(p)if p then xmin=M.min(xmin,p[1]);xmax=M.max(xmax,p[1]);ymin=M.min(ymin,p[2]);ymax=M.max(ymax,p[2])end end
    for _,path in ipairs(g.lines) do for _,p in ipairs(path) do add(p) end end
    for _,p in ipairs(g.marks) do add(p) end;for _,f in ipairs(g.fills) do add(f[1]);add(f[2]) end
    if xmin==M.huge then hint("当前窗口没有有效点");return end
    local w,h=257,134;local dx,dy=xmax-xmin,ymax-ymin;if dx==0 then dx=1 end;if dy==0 then dy=1 end
    dx,dy=dx*1.09,dy*1.12;if g.equal then local u=M.max(dx/w,dy/h);dx,dy=u*w,u*h end
    local l,b=(xmin+xmax-dx)/2,(ymin+ymax-dy)/2
    local function pix(p)return 46+(p[1]-l)*w/dx,52+h-(p[2]-b)*h/dy end
    box(45,51,w+2,h+2,255)
    for _,f in ipairs(g.fills) do local x,y=pix(f[1]);local u,v=pix(f[2]);line(x,y,u,v,192) end
    if l<=0 and l+dx>=0 then local x=pix({0,0});line(x,52,x,52+h,205) end
    if b<=0 and b+dy>=0 then local _,y=pix({0,0});line(46,y,46+w,y,205) end
    for n,path in ipairs(g.lines) do local last
        for _,p in ipairs(path) do if p then local x,y=pix(p)
            if last then line(last[1],last[2],x,y,n==1 and 35 or 112) end;last={x,y}
            else last=nil end end
    end
    for _,p in ipairs(g.marks) do local x,y=pix(p);box(x-2,y-2,4,4,35) end
    txt(2,52,string.format("%.3g",b+dy),86,7);txt(2,174,string.format("%.3g",b),86,7)
    txt(46,188,string.format("%.3g",l),86,7);txt(253,188,string.format("%.3g",l+dx),86,7);hint(g.legend)
end
local function atlas(key,x,y)
    local hex=ATLAS[key];if not hex then return end
    local p=1;local function byte()local a=tonumber(hex:sub(p,p+1),16);p=p+2;return a end
    local width=byte()+256*byte();local h=byte()+256*byte()
    for row=0,h-1 do local cx=x;local runs=byte()
        for i=1,runs do local skip,w,tone=byte(),byte(),byte();cx=cx+skip;if w>0 then box(cx,y+row,w,1,tone) end;cx=cx+w end end
end
local function exact(s,x,y)if s=="未定义" then txt(x,y,s,75,10) else atlas("@"..s,x,y) end end
local function wrap(s)
    local rows,buf,w={},"",0
    for c in s:gmatch("[%z\1-\127\194-\244][\128-\191]*") do
        local n=#c>1 and 12 or 7;if w+n>286 and #buf>0 then rows[#rows+1]=buf;buf="";w=0 end;buf=buf..c;w=w+n
    end
    if #buf>0 then rows[#rows+1]=buf end;return rows
end
local first,entries=1,{}
function on.paint(ctx)
    gc=ctx;local W,H=win:width(),win:height();scale=M.min(W/320,H/232);ox=M.floor((W-320*scale)/2);oy=M.floor((H-232*scale)/2)
    color(241);gc:fillRect(0,0,W,H);box(0,0,320,23,255);txt(7,2,CAPTION,25,12)
    txt(160,4,"工具",60,9);txt(211,4,"参数",60,9);txt(264,4,"图形",60,9)
    if editing~=nil then
        title(SPECS[sel][2][cur][2]);box(7,58,306,38,255)
        txt(11,67,editing:sub(M.max(1,editpos-29),editpos).."|"..editing:sub(editpos+1,editpos+30),34,10)
        txt(8,115,"直接输入替换原值，左右键移动光标。",78,9)
        hint("Enter 保存，Esc 取消。列表使用英文逗号。");return
    end
    if view=="tools" then title("选择工具");first=list(menu,sel);hint("方向键选择，Enter 打开。Tab 切换视图。")
    elseif view=="num" then
        title(menu[sel]);evaluate();entries={}
        for i,f in ipairs(SPECS[sel][2]) do entries[i]={f[2],raw[sel][i]} end
        for _,r in ipairs(rows or {}) do entries[#entries+1]=r end
        first=firstrow(cur,#entries,8)
        for i=first,M.min(#entries,first+7) do local y=49+(i-first)*20
            box(6,y,308,19,255);if cur==i then box(6,y,3,19,42)end
            txt(12,y+2,entries[i][1],43,8);txt(174,y+1,fmt(entries[i][2]):sub(1,24),32,9)
        end;hint(err or "Enter 编辑，Tab 查看图形，Esc 返回工具。")
    elseif view=="plot" then
        title(menu[sel]);evaluate();if err then hint(err) else graph=graph or othergraph();drawgraph(graph) end
    elseif view=="book" then title("BC 公式表");first=list(namesof(TOPICS),group);hint("上下选主题，Enter 阅读")
    elseif view=="card" then
        local g=TOPICS[group];title(g[3][card]);txt(10,48,g[1].."  "..g[2],85,8)
        box(5,65,310,146,255);atlas(g[3][card],10,66);hint("左右键翻卡，Esc 返回目录")
    elseif view=="quickmenu" then title("特殊值速查");first=list(QUICKN,qgroup);hint("上下选类别，Enter 查看")
    elseif view=="quick" or view=="circle" then
        if qgroup~=1 and view~="circle" then
            local key=QUICKC[qgroup][card];title(key);box(5,60,310,148,255);atlas(key,10,61)
        else
            local a=ANGLES[angle];title(a[1].."°  =");exact(a[2],81,24)
            if view=="circle" then
                local cx,cy,r=98,127,64;local last
                for i=0,72 do local t=i*M.pi/36;local p={cx+r*M.cos(t),cy-r*M.sin(t)}
                    if last then line(last[1],last[2],p[1],p[2],65)end;last=p end
                line(cx-r-7,cy,cx+r+7,cy,165);line(cx,cy-r-7,cx,cy+r+7,165)
                local t=a[1]*M.pi/180;local x,y=cx+r*M.cos(t),cy-r*M.sin(t);line(cx,cy,x,y,35);box(x-2,y-2,4,4,35)
                txt(185,66,"横坐标 cos",80,9);exact(a[3][2],185,86);txt(185,132,"纵坐标 sin",80,9);exact(a[3][1],185,150)
            else
                for i,n in ipairs({"sin","cos","tan","csc","sec","cot"}) do
                    local x=7+M.floor((i-1)/3)*155;local y=61+((i-1)%3)*45;box(x,y,149,40,255);txt(x+6,y+9,n,69,10);exact(a[3][i],x+45,y+3)
                end
            end
        end;hint("左右换值，Enter 换类，Tab 看单位圆")
    elseif view=="templates" then title("解题模板");first=list(namesof(TEMPLATES),group);hint("方向键选择，Enter 阅读")
    elseif view=="template" then
        title(TEMPLATES[group][1]);box(5,54,310,153,255);local data=wrap(TEMPLATES[group][2])
        for i=scroll+1,M.min(scroll+7,#data) do txt(10,58+(i-scroll-1)*20,data[i],38,9)end;hint("上下滚动，左右换题型，Esc 返回目录")
    elseif view=="periodic" or view=="element" then
        local e=ELEMENTS[z];title(z.."  "..e[2].."  "..e[4].."  "..e[3])
        if view=="periodic" then
            for i,v in ipairs(ELEMENTS) do local x=7+(v[5]-1)*17;local y=50+(v[6]-1)*16+(v[6]>=8 and 4 or 0)
                box(x,y,16,15,i==z and 210 or 255);txt(x+1,y+1,v[2],30,7) end
            hint("方向键选元素，Enter 查属性。输入原子序数可跳转。")
        else
            for i=scroll+1,M.min(#e[7],scroll+8) do local y=48+(i-scroll-1)*20;box(6,y,308,19,255);txt(10,y+2,e[7][i][1],70,8);txt(160,y+2,e[7][i][2],28,8) end
            hint("上下滚动，左右选元素，Esc 返回周期表")
        end
    end
end
local jump=""
function on.arrowKey(key)
    local up=key=="up" or key=="left";local delta=up and -1 or 1
    if editing~=nil then editpos=M.max(0,M.min(#editing,editpos+delta));fresh=false
    elseif view=="tools" then sel=1+(sel-1+delta)%#menu;clear();group,card,scroll,qgroup=1,1,0,1
    elseif view=="num" then cur=M.max(1,M.min(#entries,cur+delta))
    elseif view=="plot" and SUBJECT=="calculus" and sel==3 then variant=1+(variant-1+delta)%3;clear()
    elseif view=="book" then group=1+(group-1+delta)%#TOPICS;card=1
    elseif view=="card" then
        card=card+delta;if card<1 then group=1+(group-2)%#TOPICS;card=#TOPICS[group][3] elseif card>#TOPICS[group][3] then group=1+group%#TOPICS;card=1 end
    elseif view=="quickmenu" then qgroup=1+(qgroup-1+delta)%#QUICKN;card=1
    elseif view=="quick" or view=="circle" then if qgroup==1 or view=="circle" then angle=1+(angle-1+delta)%#ANGLES else card=1+(card-1+delta)%#QUICKC[qgroup] end
    elseif view=="templates" then group=1+(group-1+delta)%#TEMPLATES
    elseif view=="template" then if key=="left" or key=="right" then group=1+(group-1+delta)%#TEMPLATES;scroll=0 else scroll=M.max(0,M.min(#wrap(TEMPLATES[group][2])-7,scroll+delta)) end
    elseif view=="periodic" or view=="element" then
        jump="";if key=="left" or key=="right" then z=1+(z-1+delta)%118;scroll=0
        elseif view=="element" then scroll=M.max(0,M.min(#ELEMENTS[z][7]-8,scroll+delta))
        else local found=false;for s=1,9 do local rr=1+(ELEMENTS[z][6]-1+s*delta)%9
            for i,e in ipairs(ELEMENTS) do if e[5]==ELEMENTS[z][5] and e[6]==rr then z=i;found=true;break end end;if found then break end end end
    end;invalidate()
end
function on.enterKey()
    if editing~=nil then raw[sel][cur]=editing;editing=nil;rows,graph,err=nil,nil,nil
    elseif view=="tools" then openview("num")
    elseif view=="num" and cur<=#SPECS[sel][2] then editing=raw[sel][cur];editpos=#editing;fresh=true
    elseif view=="book" then view="card";card=1
    elseif view=="quick" or view=="circle" then view="quickmenu"
    elseif view=="quickmenu" then view="quick";card=1
    elseif view=="templates" then view="template";scroll=0
    elseif view=="periodic" then view="element";scroll=0;jump="" end;invalidate()
end
function on.escapeKey()
    if editing~=nil then editing=nil
    elseif view=="card" then view="book"
    elseif view=="template" then view="templates"
    elseif view=="element" then view="periodic";jump=""
    elseif view=="quickmenu" or view=="circle" then view="quick"
    else view="tools" end;invalidate()
end
function on.tabKey()
    if editing~=nil then on.enterKey();return end
    if view=="tools" then openview("num") elseif view=="num" then openview("plot")
    elseif view=="quick" then qgroup=1;view="circle" elseif view=="circle" then view="quick"
    elseif view=="book" or view=="templates" or view=="periodic" then on.enterKey() else view="tools" end;invalidate()
end
function on.backspaceKey()
    if editing~=nil then if fresh then editing="";editpos=0;fresh=false elseif editpos>0 then editing=editing:sub(1,editpos-1)..editing:sub(editpos+1);editpos=editpos-1 end end;invalidate()
end
function on.charIn(ch)
    if editing~=nil then
        if fresh then editing="";editpos=0;fresh=false end
        if #editing+#ch<=640 then editing=editing:sub(1,editpos)..ch..editing:sub(editpos+1);editpos=editpos+#ch end
    elseif view=="periodic" and ch:match("^%d$") then jump=jump..ch;if #jump>3 or tonumber(jump)>118 then jump=ch end;if tonumber(jump)>0 then z=tonumber(jump) end
    elseif ch=="1" then openview("tools") elseif ch=="2" then openview("num") elseif ch=="3" then openview("plot") end;invalidate()
end
function on.mouseDown(xx,yy)
    local x,y=(xx-ox)/scale,(yy-oy)/scale
    if editing then return end
    if y<23 and x>150 then openview(x<201 and "tools" or x<255 and "num" or "plot");return end
    if view=="tools" and y>=49 and y<203 then sel=M.min(#menu,first+M.floor((y-49)/22));clear();group,card,qgroup=1,1,1;openview("num")
    elseif view=="num" and y>=49 and y<209 then cur=M.min(#entries,first+M.floor((y-49)/20));on.enterKey()
    elseif (view=="book" or view=="templates" or view=="quickmenu") and y>=49 and y<203 then
        local i=first+M.floor((y-49)/22)
        if view=="book" then group=M.min(#TOPICS,i) elseif view=="templates" then group=M.min(#TEMPLATES,i) else qgroup=M.min(#QUICKN,i) end;on.enterKey()
    elseif view=="periodic" then
        for i,v in ipairs(ELEMENTS) do local xx=7+(v[5]-1)*17;local yy=50+(v[6]-1)*16+(v[6]>=8 and 4 or 0)
            if x>=xx and x<xx+17 and y>=yy and y<yy+16 then z=i;on.enterKey();break end end
    elseif view=="element" then on.arrowKey(y<123 and "up" or "down")
    elseif view=="template" or view=="card" or view=="quick" or view=="circle" then on.arrowKey(x<160 and "left" or "right") end;invalidate()
end
function on.save() return {values=raw,selected=sel} end
function on.restore(state)
    if type(state)=="table" and type(state.values)=="table" then
        for i,spec in ipairs(SPECS) do local v=state.values[i];if type(v)=="table" and #v==#spec[2] then raw[i]=v end end
        sel=M.max(1,M.min(#menu,tonumber(state.selected) or 1));clear()
    end
end
if toolpalette then toolpalette.register({{"视图",{"工具",function()openview("tools")end},{"参数",function()openview("num")end},{"图形",function()openview("plot")end}}}) end
