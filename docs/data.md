# 元素数据

此目录中的事实数据导出自 mendeleev 的固定数据库版本。应用离线读取 [118 个元素的数据](../shared/elements.json)，导出过程和字段映射见 [import_elements.py](../tools/import_elements.py)。数据版本为 [b30426e 的原始数据库](https://github.com/lmmentel/mendeleev/blob/b30426e51267179861f217ef02e46605250718aa/mendeleev/elements.db)。各字段的定义、单位和原始文献见 [mendeleev 数据说明](https://mendeleev.readthedocs.io/en/latest/data.html)。

| 显示项目 | 解释 |
| --- | --- |
| 原子、计算、共价与范德华半径 | Slater 原子半径、Rahm 计算半径、Cordero 共价半径和数据库收录的范德华半径分别展示，单位均为 pm。它们测量或描述不同的边界。 |
| 金属及离子半径 | 金属半径使用数据库的金属半径字段。Shannon 离子半径按元素、电荷、配位和自旋列出。罗马数字表示配位数，HS 和 LS 分别为高、低自旋。 |
| 质量与电子结构 | 手持机显示数据库列出的质量、电子排布、周期、族和区块。部分放射性元素的质量条目采用代表性核素的信息。 |
| 电离与成键 | 电负性采用 Pauling 标度。第一和第二电离能取相应电荷态，按 1 eV/粒子等于约 96.4853 kJ/mol 换算。数据库注明理论或半经验来源的条目保留标记。电子亲和能仍用 eV。 |
| 物理性质 | 密度、比热、热导率、气相生成焓、偶极极化率及有数据的相变温度列在属性页。可用的同素异形体记录分别列出。 |

「未收录」表示该字段缺少来源值。超重元素的多种半径与电离性质没有完整数据。数据表同时保存字段名称和单位，两个平台直接使用同一份记录。离线数据库可用 `python -B tools/import_elements.py /path/to/elements.db` 重新导出。

半径数值可追溯至 [Slater 原子半径](https://doi.org/10.1063/1.1725697)、[Cordero 等人的共价半径](https://doi.org/10.1039/B801115J)、[Rahm 等人的计算半径](https://doi.org/10.1002/chem.201602949) 和 [Shannon 有效离子半径](https://doi.org/10.1107/S0567739476001551)。
