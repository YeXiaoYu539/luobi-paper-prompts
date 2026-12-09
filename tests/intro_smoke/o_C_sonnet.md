## 重写后的引言

**1. Introduction**

Inspection robots in tunnels and long corridors must localize without satellite positioning, and along the direction of travel the wall geometry barely changes. LiDAR-inertial odometry (LIO), which estimates motion by registering successive LiDAR scans while an inertial measurement unit (IMU) predicts the motion between scans, is a natural choice for such platforms 【引用：LIO 代表性方法，如 LOAM、LIO-SAM、FAST-LIO2】. In a straight tunnel, however, almost no surface normal points along the tunnel axis. Point-to-plane scan matching, which aligns scan points to local planar patches, therefore has no constraint in that direction. The estimate can slide back and forth along the axis while the optimizer still reports convergence. This failure is known as geometric degeneracy: the geometry no longer determines the pose in one or more directions.

Existing LIO methods fall into two groups with respect to this problem. The first group does not handle degeneracy 【引用：未处理退化的 LIO 方法】. These methods work well when the geometry is rich, but in a straight tunnel they accept the unconstrained, drifting solution because the optimizer shows no sign of failure. The second group detects degeneracy and stops updating the degenerate direction 【引用：退化检测类 LIO / 点云配准方法】. This prevents wrong corrections, but the axial direction is then driven only by the IMU, and position error along the axis grows quickly with time. Detection alone avoids a wrong correction; it does not supply a missing one.

The closest works to ours are the methods that detect degeneracy and then stop updating the degenerate direction 【引用：最接近的"检测到退化后停止更新退化方向"的具体论文】 【待补：逐一写清这些工作与本文的差别，一两句话即可；需先查清具体论文】. They share our setting and our detection step. They differ in that they leave the degenerate direction unconstrained by any measurement, whereas we add a measurement that constrains it.

Our key observation is that wall reflectance varies along the tunnel axis, because of seams, painted markings and stains, and that LiDAR intensity records this variation. Intensity can therefore supply the constraint that geometry lacks. We build this into a LIO system with two designs. First, we add an intensity residual, which penalizes the mismatch between measured wall intensity and the intensity expected at the predicted pose, so that axial motion is constrained by appearance rather than shape 【待补：强度残差的具体定义，以及是否对距离、入射角做强度校正】. Second, we enable this residual only in the directions judged degenerate. The reason is that in ordinary scenes geometry already constrains the pose, and leaving the residual off there keeps the system's behavior unchanged where it already works.

We evaluated the method on 4.2 km of self-collected data from three tunnels. Against the same system without the intensity residual, axial drift falls from 1.9% to 0.3% of distance traveled. 【待补：与其他公开方法的对比结果与对比对象】 The method has two limits. It gives no benefit when wall intensity is uniform, for example on freshly painted white walls, because the residual then carries no axial information. We have also tested it on only one LiDAR model.

Our contributions are as follows.

- **An intensity residual for degenerate directions.** We introduce a residual built on wall reflection intensity that constrains the axial direction in which point-to-plane matching is unconstrained. We test this by comparing axial drift with and without the residual on the same system; on 4.2 km of data from three tunnels, drift falls from 1.9% to 0.3% of distance traveled.
- **Degeneracy-gated activation.** We enable the intensity residual only in directions judged degenerate, so that behavior in non-degenerate scenes is unchanged. 【待补：用于检验"普通场景下行为不变"的实验，例如在非退化场景中对比开启/关闭强度残差的精度】
- **Comparison with existing practice and boundary analysis.** We compare against other public methods, including those that stop updating the degenerate direction, and we report the conditions where the method fails (uniform wall intensity, single LiDAR model). 【待补：对比方法与结果；均匀强度墙面的测试结果；第二款激光雷达上的测试】

---

## 修改说明表

| 改了哪里 | 为什么改 | 对应要求 |
|---|---|---|
| 删除"With the rapid development of robotics and autonomous driving..." 开头，改为隧道巡检场景加无卫星定位、几何不变 | 原开头是空泛套话，没有交代问题和场景 | 结构 1 |
| 第一段加入点到面匹配缺少轴向法向量、沿轴滑动但优化器仍显示收敛的机理 | 原文只说"性能会下降"，没有条件、失败和原因 | 结构 2 |
| 删去原文对 LOAM、LIO-SAM、FAST-LIO2 的逐个罗列，改为按"不处理退化 / 检测并停止更新"两类写，每类说明能做到什么、差在哪 | 原文按点名罗列，且没有说明差距 | 结构 3 |
| 新增"最接近工作"一段，用两句话区分"只停止更新"与"补上约束"；具体论文标【待补】 | 原文没有最接近的工作；清单里论文未查清，不能编造 | 结构 4、内容 2 |
| 把"本文做了什么"提前到第四段，约在全文三分之一处 | 领域期刊要求在前三分之一出现 | 结构 5 |
| 两个设计后各跟一句理由（强度补轴向约束；只在退化方向启用以保持普通场景行为） | 原文只列"First, Second, Third"，没有理由 | 结构 6 |
| 原文第三个设计"紧耦合集成"和"退化检测模块"，改为按清单的两个设计，不再把退化检测当作本文贡献 | 清单中设计二是"只在退化方向启用强度残差"，没有新提出检测模块；原文与清单不符 | 内容 1 |
| 删除"extensive experiments on several datasets""state-of-the-art""very robust" | 清单只有三条隧道 4.2 公里自采数据，没有公开数据集或最先进依据 | 内容 1、3 |
| 改为 1.9% 降到 0.3%，并写明对比对象是不加强度残差的同一系统 | 补上数字和限定条件 | 内容 3 |
| 增加边界一句：强度均匀的墙面无效、只测过一款激光雷达 | 清单第 7 条要求，原文没有 | 内容 1 |
| 贡献写成 3 条列表，每条对应一处不足并可检验 | 原文无贡献列表；领域期刊用列表 | 结构 7 |
| 删除"The rest of this paper is organized as follows" | 未见本刊要求，不写 | 结构 8 |
| 首次出现时解释 LIO、点到面匹配、几何退化 | 核心术语需一句话解释 | 内容 4 |
| 全文约 700 词，未新增数据集、数字或文献 | 对应领域期刊篇幅约 750 词（与要求略有出入，可由待补内容补足） | 结构 8、内容 1 |

---

## 全部【待补】与【引用】清单

**【待补】**
1. 最接近的"检测到退化后停止更新退化方向"的具体论文，以及本文与每一项的差别（一两句话）。（第三段）
2. 强度残差的具体定义，以及是否对距离、入射角做强度校正。（第四段）
3. 与其他公开方法的对比结果和对比对象。（第五段、第三条贡献）
4. 检验"普通场景下行为不变"的实验，例如在非退化场景中对比开启与关闭强度残差。（第二条贡献）
5. 均匀强度墙面的测试结果，以及在第二款激光雷达上的测试。（第三条贡献）
6. （建议确认）是否已有利用反射强度的激光里程计工作，以便判断新颖性表述是否安全；清单中未提供，因此引言里没有写"首次"。

**【引用】**
1. LIO 代表性方法，如 LOAM、LIO-SAM、FAST-LIO2。（第一段）
2. 未处理退化的 LIO 方法。（第二段）
3. 退化检测类 LIO / 点云配准方法。（第二段）
4. 最接近的"检测到退化后停止更新退化方向"的具体论文。（第三段）
