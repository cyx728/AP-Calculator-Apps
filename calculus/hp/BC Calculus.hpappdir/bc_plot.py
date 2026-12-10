"""Geometry for the physical Plot key. All coordinates here are mathematical."""
import math
from bc_math import optional


def scene(tool, d, variant=2):
    lines, fill = [], []
    marks = list(d.get("marks", []))
    equal = tool in (0, 3, 8)
    if tool == 2:
        xs, ys = d["xs"], d["ys"]
        pts = list(zip(xs, ys))
        for i in range(len(xs)-1):
            a, b = xs[i], xs[i+1]
            u, v = ys[i], ys[i+1]
            if variant == 0:
                v = u
            if variant == 1:
                u = v
            lines.append(([(a,0),(a,u),(b,v),(b,0)], 1))
            for j in range(9):
                t = (j+0.5)/9
                x, y = a+t*(b-a), u+t*(v-u)
                fill.append(((x,0),(x,y),y >= 0))
        lines.append((pts, 0))
        marks = pts
        labels = (("左端矩形","右端矩形","梯形")[variant],"数据点")
    else:
        a,b,f = d["a"],d["b"],d["f"]
        n = 112
        axis = [a+(b-a)*i/n for i in range(n+1)]
        g = d.get("g")
        if tool in (0,8):
            outer, inner = [], []
            for t in axis:
                r = f(t)
                co,si = math.cos(t),math.sin(t)
                p = (r*co,r*si)
                outer.append(p)
                if tool == 0:
                    q = g(t)
                    s = (q*co,q*si)
                    inner.append(s)
                    if q == 0 or r >= q:
                        fill.append((s,p,True))
            lines.append((outer,0))
            if inner:
                lines.append((inner,1))
            labels = ("外半径 R(T)", "内半径 r(T)") if inner else ("极曲线 r(T)", "指定点")
        elif tool == 3:
            x,y = d["start"]
            pts = [(x,y)]
            for i in range(1,len(axis)):
                lo,hi = axis[i-1],axis[i]
                mid = (lo+hi)/2
                x += (hi-lo)*(f(lo)+4*f(mid)+f(hi))/6
                y += (hi-lo)*(g(lo)+4*g(mid)+g(hi))/6
                pts.append((x,y))
            lines.append((pts,0))
            marks = [pts[0],pts[-1]]
            labels = ("粒子轨迹","起点 / 终点")
        elif tool == 7:
            pts = [(x,d["section"](x)) for x in axis]
            lines.append((pts,0))
            fill = [((x,0),(x,y),True) for x,y in pts]
            labels = ("截面积 A(x)","阴影面积为体积")
        else:
            p,q = [],[]
            for x in axis:
                u = optional(f,x)
                v = optional(g,x) if g is not None else 0
                p.append(None if u is None else (x,u))
                q.append(None if v is None else (x,v))
                if tool in (1,6) and u is not None and v is not None:
                    fill.append(((x,v),(x,u),u>=v))
            lines.append((p,0))
            if g is not None:
                lines.append((q,1))
            labels = ("f(x)", "最小值 / 最大值" if tool==9 else "切线" if tool==5 else "g(x)" if g is not None else "带符号面积")
    points = [p for path,col in lines for p in path if p is not None]
    for p,q,sign in fill:
        points.append(p)
        points.append(q)
    if tool in (0,8):
        points.append((0,0))
    if not points:
        raise ValueError("此窗口内没有可显示的点")
    xx = [p[0] for p in points]
    yy = [p[1] for p in points]
    return lines,fill,marks,(min(xx),max(xx),min(yy),max(yy)),equal,labels


def window(bounds, equal, width, height):
    x0,x1,y0,y1 = bounds
    cx,cy = (x0+x1)/2,(y0+y1)/2
    dx,dy = x1-x0,y1-y0
    if dx == 0:
        dx = 1 if equal else max(1,abs(cx)*0.1)
    if dy == 0:
        dy = 1 if equal else max(1,abs(cy)*0.1)
    dx,dy = dx*1.12,dy*1.16
    if equal:
        unit = max(dx/width,dy/height)
        dx,dy = unit*width,unit*height
    return cx-dx/2,cx+dx/2,cy-dy/2,cy+dy/2
