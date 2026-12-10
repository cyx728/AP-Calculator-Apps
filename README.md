# AP 计算器工具

HP Prime 和 TI-Nspire CX CAS 上的六款中文离线应用，覆盖微积分 BC、统计和化学。选择科目和机型即可下载。每个安装包有独立的 Release、版本标签和 SHA-256 校验值。

| 科目 | HP Prime | TI-Nspire CX CAS |
| --- | --- | --- |
| 微积分 BC | [安装包与版本说明](https://github.com/cyx728/AP-Calculator-Apps/releases/tag/calculus-hp-v1.0.0) | [安装包与版本说明](https://github.com/cyx728/AP-Calculator-Apps/releases/tag/calculus-ti-v1.0.0) |
| AP 统计 | [安装包与版本说明](https://github.com/cyx728/AP-Calculator-Apps/releases/tag/statistics-hp-v1.0.0) | [安装包与版本说明](https://github.com/cyx728/AP-Calculator-Apps/releases/tag/statistics-ti-v1.0.0) |
| AP 化学 | [安装包与版本说明](https://github.com/cyx728/AP-Calculator-Apps/releases/tag/chemistry-hp-v1.0.0) | [安装包与版本说明](https://github.com/cyx728/AP-Calculator-Apps/releases/tag/chemistry-ti-v1.0.0) |

![微积分公式排版、统计推断和元素半径的实际运行画面](docs/apps.png)

## 安装和按键

**HP Prime**　解压对应的 ZIP，把整个 `.hpappdir` 文件夹拖到 HP Connectivity Kit 左侧的计算器名称上。在手持机按 **Apps** 打开应用。**Symb** 选工具，**Num** 输入参数、查看结果，**Plot** 看图。点输入行或按 Enter 编辑，再按 Enter 保存，Esc 取消编辑。输入框中先按左右键可以修改原式，直接键入会替换它。

**TI-Nspire CX CAS**　用 TI-Nspire CX CAS Student Software 打开 `.tns`。传至兼容手持机后，从「我的文档」打开同一文件。顶部的「工具」「参数」「图形」可以点击，也可用数字键 **1、2、3** 切换。方向键选行，Enter 编辑或确认，Esc 返回，Tab 切换视图。公式、数表和周期表都随文档分发。

**kArmTI 第一代 CX CAS 模拟器**　在 **Link → USB Link Connect** 接通虚拟连接。从 **Link → USB Explorer** 进入 **My Documents**，新建 `AP Calculator Apps` 文件夹。在 **Link → Set Target Folder** 输入 `/AP Calculator Apps`，用 **Link → Send TI Doc(s)** 选取三个 `.tns`。传输完成后执行 **File → Save Flash**。在计算器主屏按 **2** 进入「我的文档」，展开该文件夹，选中科目后按 Enter。

## 微积分 BC

十项计算工具包括极坐标面积、速率积分与平均值、不等距表格估算、平面粒子运动、零点与交点、导数与切线、直角坐标面积、截面积与体积、极坐标弧长与切线、闭区间最值。

在「极坐标面积」输入外半径 `2*sin(t)^2`、内半径 `0.5`、角度上下限 `pi/6` 和 `5*pi/6`，面积为 **2.0667692**。切换到图形可看见两条边界及其夹住的区域。这组参数来自 2025 年 BC 自由回答题第 2 题。粒子运动工具也可从已知终点反向积分，2024 年第 2 题在前两秒的总路程为 **15.901715**。 [2025 年评分标准](https://apcentral.collegeboard.org/media/pdf/ap25-sg-calculus-bc.pdf) · [2024 年评分标准](https://apcentral.collegeboard.org/media/pdf/ap24-sg-calculus-bc.pdf)

「BC 公式表」将 *Formulas and Theorems* 原书第 433 至 440 页涉及的内容整理为 **15 个主题、44 张中文卡片**。每张卡标明对应页码。分数、积分上下限、求和、根号和泰勒余项使用同一份数学排版源。进入主题后用左右键翻卡。「特殊值速查」提供 **17 个角的六种三角函数精确值**，还可查反三角主值、指数对数与常用极限。HP 按 Plot、TI 在三角值页按 Tab，可在单位圆上看当前角。

角度统一用弧度。积分区间应使极坐标目标区域恰好描一遍。两条非负曲线互换内外关系时，可在交点处分段。零点和最值采用有限采样与局部细化，处理密集零点、快速振荡或间断点时应缩小区间。 [HP 源码与安装目录](calculus/hp/) · [TI 源码与文档](calculus/ti/)

## AP 统计

十项工具覆盖单比例和两比例推断、单样本 t、配对 t、两独立样本 Welch t、卡方检验、线性回归与斜率推断、正态概率、二项分布和描述性统计。推断工具给出统计量、适用的尾概率或区间。图形页可查看样本与回归直线、二项概率质量、观察与期望频数等。

「解题模板」有 **14 个题型**。每个模板说明要定义的参数、应检查的条件和结论应落到的情境。2015 年练习卷第 11 题对同一批人分别测量坐姿和站姿脉搏，适用配对 t 检验。先将差值统一为「坐姿减站姿」，再检验总体平均差是否为零。两比例检验按相等比例的原假设计算合并标准误，区间使用两组分别估计的标准误。

用单比例工具输入 **56 次成功、100 次试验、原假设比例 0.5**，应得到样本比例 **0.56**、检验统计量 **1.2** 和右尾概率约 **0.11507**。置信水平输入 `0.95`，数据列表用英文逗号分隔。 [HP 安装目录](statistics/hp/) · [TI 文档](statistics/ti/) · [统计自由回答题资料](https://apcentral.collegeboard.org/courses/ap-statistics/exam/past-exam-questions)

## AP 化学

十一项计算工具覆盖化学计量与限量试剂、稀释、滴定当量点、弱酸、缓冲液、理想气体、量热、自由能与平衡、电化学、一级动力学和比尔定律。输入行标注单位。图形页改变一个输入，显示相应结果的变化。「解题模板」的 **20 个题型**包括周期趋势、等电子体、离子配位、分子间作用力、溶解平衡、滴定曲线和实验误差。

「元素周期表」可浏览 **118 个元素**。左右键切换原子序数，上下键沿表列移动，Enter 打开属性，进入后用上下键滚动。查表时还可从数字键输入原子序数。以钠为例，Slater 原子半径为 **180 pm**、Rahm 计算半径为 **225 pm**、Cordero 共价半径为 **166 pm**、范德华半径为 **227 pm**。钠离子在六配位下的 Shannon 离子半径为 **102 pm**。比较周期趋势时应选择同一半径定义，比较离子时还要核对价态、配位数和自旋。缺失值显示为「未收录」。

滴定例题中，10.0 mL 一元酸消耗 16.0 mL、0.0550 mol/L 的碱，酸浓度为 **0.0880 mol/L**。弱酸工具使用单质子模型并忽略水的自电离，缓冲液工具要求中和后弱酸和共轭碱均有剩余。 [HP 安装目录](chemistry/hp/) · [TI 文档](chemistry/ti/) · [元素数据来源与单位](docs/data.md) · [2025 年化学评分标准](https://apcentral.collegeboard.org/media/pdf/ap25-sg-chemistry.pdf)

## 双平台开发与验证

六个安装目录按 `科目/hp` 和 `科目/ti` 排列。HP 使用原生应用视图入口和机内 MicroPython。TI 使用文档内的 Lua，适用于第一代 CX CAS 的脚本运行环境。两端共用统计与化学的字段、约束、计算步骤、模板、元素目录和微积分公式图形。微积分数值内核分别用 Python 和 Lua 实现，以同一组输入逐项比对结果。 [共享计算与模板定义](shared/subjects.py) · [公式排版源](shared/formulas.txt) · [HP 视图入口](calculus/hp/BC%20Calculus.ppl) · [TI 视图代码](shared/ti_ui.lua)

构建需要 Python 3、Pillow、PyMuPDF 和 Luna。重新排版公式还需要装有 xeCJK 与 Fandol 字体的 XeLaTeX。已生成的字形资源随仓库提供。Luna 路径可用 `--luna` 指定，Lua 一致性检查使用 `texlua` 或通过 `--lua` 指定其他 Lua 可执行文件。 [Luna 打包器](https://github.com/ndless-nspire/Luna) · [HP 应用模板来源](https://github.com/JordiRigau/hp-prime-kit) · [模板许可](licenses/hp-template.txt)

```sh
python -m pip install Pillow PyMuPDF
python -B tools/render_formulas.py
python -B tools/build.py --luna luna --lua-out build/lua
python -B -m unittest discover -s tests -v
python -B tests/check_lua.py build/lua
python -B tools/package.py build/release
```

回归检查覆盖三科默认输入、真题数值、非法参数、全部特殊角和元素半径定义。Lua 检查使用实际送入 Luna 的脚本，逐项与桌面数值结果比对，并执行每种计算图形、每张公式卡、所有特殊角和 118 个元素详情的绘制路径。

v1.0.0 的三款 HP 应用经 Windows 11 上的 HP Connectivity Kit 写入实体 HP Prime，刷新设备目录后逐文件核对了程序和数据。上图展示 HP Prime 官方模拟器和 TI Student Software 的运行画面。另在 kArmTI v1.31 的第一代 CX CAS 系统 3.2.3.1233 上，分别打开三份文档，核对了极坐标公式、单比例检验输出及钠的半径。
