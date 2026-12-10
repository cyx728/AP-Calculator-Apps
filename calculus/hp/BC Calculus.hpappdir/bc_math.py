"""AP Calculus BC numerical tools. Shared by the HP Prime and desktop checks."""
import math


def real(value):
    if not isinstance(value, (int, float)) or not (-1e100 < value < 1e100):
        raise ValueError("数值超出范围或不属于实数")
    return value


FUNCTIONS = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "exp": math.exp, "ln": math.log, "log": math.log10,
    "sqrt": math.sqrt, "abs": abs,
}
ALIASES = {"arcsin": "asin", "arccos": "acos", "arctan": "atan"}
NAMES = dict(FUNCTIONS)
NAMES["pi"] = math.pi
NAMES["e"] = math.e


def expression(text, constant=False):
    """Compile calculator notation once. Only numeric tokens reach eval."""
    s = text.strip().lower().replace("π", "pi").replace("θ", "x")
    s = s.replace("−", "-").replace("×", "*").replace("÷", "/").replace("√", "sqrt")
    if not s or len(s) > 200:
        raise ValueError("请输入 1 至 200 个字符")
    i, depth, value_before, wants_paren = 0, 0, False, False
    pieces = []
    while i < len(s):
        ch = s[i]
        if ch.isspace():
            i += 1
            continue
        if wants_paren and ch != "(":
            raise ValueError("函数名后需要括号")
        wants_paren = False
        if ch.isdigit() or ch == ".":
            j = i
            while i < len(s) and (s[i].isdigit() or s[i] == "."):
                i += 1
            if i < len(s) and s[i] == "e":
                k = i + 1
                if k < len(s) and s[k] in "+-":
                    k += 1
                if k < len(s) and s[k].isdigit():
                    i = k + 1
                    while i < len(s) and s[i].isdigit():
                        i += 1
            token = s[j:i]
            try:
                real(float(token))
            except ValueError:
                raise ValueError("请检查数字格式")
            if value_before:
                pieces.append("*")
            pieces.append(token if "." in token or "e" in token else token + ".0")
            value_before = True
        elif "a" <= ch <= "z":
            j = i
            while i < len(s) and "a" <= s[i] <= "z":
                i += 1
            token = ALIASES.get(s[j:i], s[j:i])
            if token in ("t", "theta"):
                token = "x"
            if token == "x" and constant:
                raise ValueError("这里需要常数")
            if token != "x" and token not in NAMES:
                raise ValueError("无法识别的名称 " + token)
            if value_before:
                pieces.append("*")
            pieces.append(token)
            wants_paren = token in FUNCTIONS
            value_before = not wants_paren
        elif ch == "(":
            if value_before:
                pieces.append("*")
            pieces.append("(")
            depth += 1
            if depth > 20:
                raise ValueError("括号嵌套太深")
            value_before = False
            i += 1
        elif ch == ")":
            if not value_before or depth < 1:
                raise ValueError("请检查括号")
            pieces.append(ch)
            depth -= 1
            value_before = True
            i += 1
        elif ch in "+-*/^":
            if not value_before and ch not in "+-":
                raise ValueError("请检查运算符")
            if ch == "*" and i + 1 < len(s) and s[i + 1] == "*":
                ch = "^"
                i += 1
            pieces.append("**" if ch == "^" else ch)
            value_before = False
            i += 1
        else:
            raise ValueError("无法识别的字符 " + ch)
    if depth or not value_before:
        raise ValueError("表达式不完整")
    try:
        fn = eval("lambda x:" + "".join(pieces), NAMES)
    except (ValueError, SyntaxError):
        raise ValueError("请检查表达式")
    def checked(x):
        try:
            return real(fn(x))
        except (ArithmeticError, ValueError, TypeError):
            raise ValueError("函数在此处无定义  x = " + fmt(x))
    return checked


def number(text):
    return expression(text, True)(0)


def fmt(x):
    if x is None:
        return "未定义"
    if abs(x) < 5e-12:
        x = 0.0
    return "%.8g" % x


def integrate(f, a, b):
    if a == b:
        return 0.0
    if a > b:
        return -integrate(f, b, a)
    def simpson(lo, hi, left, mid, right):
        return (hi - lo) * (left + 4 * mid + right) / 6
    calls = [0]
    def refine(lo, hi, left, mid, right, old, tol, depth):
        center = (lo + hi) / 2
        q1, q3 = f((lo + center) / 2), f((center + hi) / 2)
        calls[0] += 2
        s1 = simpson(lo, center, left, q1, mid)
        s2 = simpson(center, hi, mid, q3, right)
        err = s1 + s2 - old
        if abs(err) <= 15 * tol:
            return s1 + s2 + err / 15
        if depth == 0 or calls[0] > 12000:
            raise ValueError("积分未收敛，请分段计算")
        return (refine(lo, center, left, q1, mid, s1, tol / 2, depth - 1)
                + refine(center, hi, mid, q3, right, s2, tol / 2, depth - 1))
    total, lo, left = 0.0, a, f(a)
    for i in range(12):
        hi = a + (b - a) * (i + 1) / 12
        mid, right = f((lo + hi) / 2), f(hi)
        old = simpson(lo, hi, left, mid, right)
        total += refine(lo, hi, left, mid, right, old, 2e-8 / 12 + 1e-8 * abs(old), 18)
        lo, left = hi, right
    return real(total)


def deriv(f, x):
    h = 0.0002 * max(1.0, abs(x))
    z = f(x)
    left = (z - f(x - h)) / h
    right = (f(x + h) - z) / h
    half_l = (z - f(x - h / 2)) / (h / 2)
    half_r = (f(x + h / 2) - z) / (h / 2)
    dl, dr = 2 * half_l - left, 2 * half_r - right
    if abs(dl - dr) > 0.00015 * max(1, abs(dl), abs(dr)):
        raise ValueError("此处无法得到稳定的双侧导数")
    return (4 * (half_l + half_r) - (left + right)) / 6


def optional(f, x):
    try:
        return f(x)
    except (ArithmeticError, ValueError, TypeError):
        return None


def roots(f, a, b):
    if b <= a:
        raise ValueError("上限必须大于下限")
    n = 160
    xs = [a + (b - a) * i / n for i in range(n + 1)]
    ys = [optional(f, x) for x in xs]
    if not any(y is not None for y in ys):
        raise ValueError("区间内没有有效的采样值")
    found = []
    def keep(x):
        if all(abs(x - p) > 2e-7 * max(1, b - a) for p in found):
            found.append(x)
    for i in range(n + 1):
        y = ys[i]
        if y is None:
            continue
        if i in (0,n):
            near = ys[1 if i==0 else n-1]
            if near is not None and abs(y) < 1e-10 * abs(near):
                keep(xs[i])
        if y == 0:
            if i and ys[i - 1] == 0 and f((xs[i] + xs[i - 1]) / 2) == 0:
                raise ValueError("曲线在部分区间重合，请缩小区间")
            keep(xs[i])
        if i == 0 or ys[i - 1] is None or ys[i - 1] * y >= 0:
            continue
        lo, hi, yl = xs[i - 1], xs[i], ys[i - 1]
        ref = max(1e-12, min(abs(yl), abs(y)))
        for j in range(55):
            mid = (lo + hi) / 2
            ym = optional(f, mid)
            if ym is None:
                break
            if abs(ym) <= 1e-8 * ref:
                keep(mid)
                break
            if yl * ym <= 0:
                hi = mid
            else:
                lo, yl = mid, ym
    # A local minimum of |f| can also be an even-multiplicity root.
    for i in range(1, n):
        l, m, r = ys[i - 1], ys[i], ys[i + 1]
        if l is None or m is None or r is None or m == 0 or l * r <= 0:
            continue
        if not (abs(m) < abs(l) and abs(m) <= abs(r)):
            continue
        lo, hi = xs[i - 1], xs[i + 1]
        valid = True
        for j in range(45):
            x1, x2 = (2 * lo + hi) / 3, (lo + 2 * hi) / 3
            y1, y2 = optional(f, x1), optional(f, x2)
            if y1 is None or y2 is None:
                valid = False
                break
            if abs(y1) < abs(y2):
                hi = x2
            else:
                lo = x1
        mid = (lo + hi) / 2
        if valid and abs(f(mid)) <= 1e-9 * max(1e-12, min(abs(l), abs(r))):
            keep(mid)
    return sorted(found)


def extrema(f,a,b):
    """Include endpoints and refine each sampled turn of a continuous function."""
    increasing(a,b)
    n=120
    xs=[a+(b-a)*i/n for i in range(n+1)]
    ys=[f(x) for x in xs]
    candidates=[(ys[0],a),(ys[-1],b)]
    for i in range(1,n):
        lo,mid,hi=ys[i-1],ys[i],ys[i+1]
        if mid>lo and mid>=hi: sign=-1
        elif mid<lo and mid<=hi: sign=1
        else: continue
        left,right=xs[i-1],xs[i+1]
        for j in range(44):
            x1,x2=(2*left+right)/3,(left+2*right)/3
            if sign*f(x1)<sign*f(x2): right=x2
            else: left=x1
        x=(left+right)/2
        candidates.append((f(x),x))
    return min(candidates),max(candidates)


# name, field labels, initial values, short explanation
TOOLS = (
    ("极坐标面积", ("外半径 R(T)", "内半径 r(T)", "角度下限", "角度上限"),
     ("2*sin(t)^2", "0.5", "pi/6", "5*pi/6"), "求两条极坐标曲线之间的面积。"),
    ("速率积分与平均值", ("净变化率 f(X)", "起始 X", "终止 X", "初始量"),
     ("7.6*atan(0.2*x)", "0", "4", "0"), "由净变化率求总变化量、平均值和最终量。"),
    ("表格积分估算", ("X 数据", "Y 数据"), ("0,3,7,12", "100,85,69,55"),
     "按实际间距计算左端和、右端和与梯形估算。"),
    ("平面粒子运动", ("水平速度 vx(T)", "竖直速度 vy(T)", "起始时间", "终止时间", "起点 x", "起点 y"),
     ("8*t-t^2", "-t+sqrt(t^1.2+20)", "0", "2", "0", "0"),
     "由速度分量求轨迹、路程和终点位置。"),
    ("零点与交点", ("f(X)", "g(X)", "区间下限", "区间上限"),
     ("2*sin(x)^2", "0.5", "0", "pi"), "求 f(X) 与 g(X) 的交点。求零点时填 g(X)=0。"),
    ("导数与切线", ("f(X)", "切点横坐标 c", "绘图半宽"),
     ("2*sin(x)^2", "1.3", "1"), "求指定点的导数，并画出该点的切线。"),
    ("直角坐标面积", ("f(X)", "g(X)", "区间下限", "区间上限"),
     ("x", "x^2", "0", "1"), "求两曲线间的几何面积与带符号积分。"),
    ("截面积与体积", ("截面类型 (1–4)", "f(X) 或外半径 R", "g(X) 或内半径 r", "区间下限", "区间上限"),
     ("1", "sqrt(x)", "x", "0", "1"), "对截面积积分，求旋转体或已知截面的体积。"),
    ("极坐标弧长与切线", ("r(T)", "角度下限", "角度上限", "指定角度 T"),
     ("1+0.5*cos(t)", "0", "pi", "pi/2"), "求弧长、半径变化率和切线斜率。"),
    ("闭区间最值", ("f(X)", "区间下限", "区间上限"),
     ("2*sin(x)^2*cos(x)", "0", "pi/2"), "比较端点和区间内的极值点，求最大、最小值。"),
)


def values(s):
    s = s.strip().strip("[]{}").replace(";", ",")
    return [number(t) for t in s.split(",")]


def increasing(a, b):
    if b <= a:
        raise ValueError("上限必须大于下限")


def solve(tool, params):
    """Return numeric results and the functions needed by the Plot view."""
    data = {}
    if tool == 2:
        xs, ys = values(params[0]), values(params[1])
        if len(xs) != len(ys) or not 2 <= len(xs) <= 60:
            raise ValueError("请输入 2 至 60 对数据")
        left, right = 0.0, 0.0
        for i in range(1, len(xs)):
            increasing(xs[i - 1], xs[i])
            dx = xs[i] - xs[i - 1]
            left += dx * ys[i - 1]
            right += dx * ys[i]
        width = xs[-1] - xs[0]
        trap = (left + right) / 2
        rows = [("左端和", left), ("右端和", right), ("梯形估算", trap),
                ("左端平均值", left / width), ("右端平均值", right / width),
                ("梯形平均值", trap / width), ("两端点割线斜率", (ys[-1] - ys[0]) / width)]
        return rows, {"xs": xs, "ys": ys}
    if tool == 5:
        f, c, span = expression(params[0]), number(params[1]), number(params[2])
        if span <= 0:
            raise ValueError("绘图半宽必须为正数")
        y, slope = f(c), deriv(f, c)
        return [("f(c)", y), ("切线斜率 f'(c)", slope), ("纵截距", y - slope * c)], {
            "f": f, "g": lambda x: y + slope * (x - c), "a": c-span, "b": c+span,
            "marks": [(c, y)]}
    if tool == 9:
        f,a,b=expression(params[0]),number(params[1]),number(params[2])
        bottom,top=extrema(f,a,b)
        return [("最大值",top[0]),("对应的 x",top[1]),("最小值",bottom[0]),("对应的 x",bottom[1]),
                ("左端点函数值",f(a)),("右端点函数值",f(b))], {
                    "f":f,"a":a,"b":b,"marks":[(bottom[1],bottom[0]),(top[1],top[0])]}
    if tool == 1:
        f, a, b, start = expression(params[0]), number(params[1]), number(params[2]), number(params[3])
        val = integrate(f, a, b)
        rows = [("带符号积分", val), ("函数平均值", val/(b-a) if a != b else None),
                ("最终量", start+val)]
        return rows, {"f": f, "a": a, "b": b}
    if tool == 8:
        f, a, b, c = expression(params[0]), number(params[1]), number(params[2]), number(params[3])
        increasing(a, b)
        if not a <= c <= b:
            raise ValueError("指定点必须在区间内")
        def arc_speed(t):
            d = deriv(f, t)
            return math.sqrt(f(t)**2 + d*d)
        rr, d = f(c), deriv(f, c)
        dx = d*math.cos(c)-rr*math.sin(c)
        dy = d*math.sin(c)+rr*math.cos(c)
        point = (rr*math.cos(c), rr*math.sin(c))
        return [("弧长", integrate(arc_speed,a,b)), ("半径变化率 dr/dT", d),
                ("切线斜率 dy/dx", dy/dx if abs(dx) > 1e-11*max(1,abs(dy)) else None),
                ("x(T)", point[0]), ("y(T)", point[1])], {
                    "f": f, "a": a, "b": b, "marks": [point]}
    offset = 1 if tool == 7 else 0
    f, g = expression(params[offset]), expression(params[offset+1])
    a, b = number(params[offset+2]), number(params[offset+3])
    data = {"f": f, "g": g, "a": a, "b": b}
    if tool == 3:
        x0, y0 = number(params[4]), number(params[5])
        def speed(t):
            return math.sqrt(f(t)**2 + g(t)**2)
        dx, dy = integrate(f,a,b), integrate(g,a,b)
        vx, vy = f(b), g(b)
        data["start"] = (x0,y0)
        return [("总路程", abs(integrate(speed,a,b))), ("终点 x", x0+dx),
                ("终点 y", y0+dy), ("终点速率", speed(b)),
                ("终点切线斜率", vy/vx if vx != 0 else None),
                ("终点加速度 ax", optional(lambda t: deriv(f,t),b)),
                ("终点加速度 ay", optional(lambda t: deriv(g,t),b))], data
    increasing(a, b)
    if tool == 0:
        def band(t):
            r, q = f(t), g(t)
            if q < 0 or (q > 0 and r < 0):
                raise ValueError("双曲线面积要求半径非负")
            return max(0, r*r - q*q) / 2
        return [("极坐标面积", integrate(band,a,b)), ("角度跨度", b-a)], data
    if tool == 4:
        hits = roots(lambda x: f(x)-g(x),a,b)
        data["marks"] = [(x,f(x)) for x in hits]
        return [("找到的交点数",len(hits))]+[("x"+str(i+1),v) for i,v in enumerate(hits)], data
    if tool == 6:
        return [("几何面积", integrate(lambda x: abs(f(x)-g(x)),a,b)),
                ("带符号积分 f−g", integrate(lambda x: f(x)-g(x),a,b))], data
    shape = number(params[0])
    if shape not in (1,2,3,4):
        raise ValueError("截面类型请输入 1 至 4")
    def section(x):
        u, v = f(x), g(x)
        if shape == 1:
            if not 0 <= v <= u:
                raise ValueError("圆环要求 R ≥ r ≥ 0")
            return math.pi * (u*u-v*v)
        width = u-v
        return (1 if shape==2 else math.pi/8 if shape==3 else 0.5)*width*width
    data["section"] = section
    return [("体积", integrate(section,a,b)), ("区间中点截面积",section((a+b)/2))], data
