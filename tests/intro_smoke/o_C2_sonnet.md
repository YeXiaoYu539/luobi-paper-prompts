## 重写后的引言

Inspection robots in tunnels and long corridors must localize without satellite positioning, in places where the wall geometry barely changes along the direction of travel. LiDAR-inertial odometry (LIO), which estimates a robot's pose by fusing LiDAR scans with inertial measurement unit (IMU) readings, suits these settings, since LiDAR gives accurate ranges and the IMU gives high-frequency motion. Representative systems such as LOAM, LIO-SAM and FAST-LIO2 perform well on public datasets 【引用：LOAM、LIO-SAM、FAST-LIO2 的原始论文】, but a straight tunnel creates a failure case that geometry alone cannot resolve.

These systems estimate pose mainly through point-to-plane scan matching, which minimizes the distance between scan points and the planes they should lie on. In a straight tunnel, almost no surface normal points along the tunnel axis, so the matching cost places no constraint on motion in that direction. The estimate can then slide back and forth along the axis while the optimizer still reports convergence. Methods that do not treat degeneracy accept these wrong corrections. Methods that detect degeneracy avoid them by no longer updating the degenerate direction, but along the axis only the IMU is then propagating the pose, and position error grows quickly with time. Neither supplies the missing axial constraint. We therefore add reflectance intensity, the strength of the LiDAR return from the wall surface, as a source of axial constraint, and use it only in directions judged degenerate (details below).

**Existing approaches.** Existing work falls into two categories. The first performs point-to-plane matching without degeneracy handling, including the systems named above 【引用：不处理退化的 LIO 方法】. These methods work well when the scene constrains every direction. In a straight tunnel, however, they have no mechanism to notice that the axial direction is unconstrained, so the estimate drifts along the axis. The second category detects degeneracy during matching and stops updating the degenerate direction 【引用：基于退化检测的 LiDAR 里程计或配准方法】. This prevents erroneous corrections, but it removes information instead of adding any: along the axis the estimate relies on the IMU alone, and the error accumulates. The work closest to ours belongs to this second category: 【待补：最接近的一两篇"检测到退化后停止更新退化方向"的具体论文，及其检测方式和处理方式】. Like these methods, we act on the directions identified as degenerate. Unlike them, we do not leave those directions to the IMU; we provide a measurement-based constraint there. 【待补：与上述论文的具体差别，须在查清论文后确认】

**Our approach.** Our key observation is that wall reflectance intensity varies along the tunnel axis (for example at seams, painted markings and stains), whereas geometry does not. This variation can supply the constraint that geometry lacks. We make two design choices. First, we add an intensity residual, a term in the scan-matching cost that compares the intensity measured on the wall with the intensity expected there. We do this because intensity changes along the axis precisely where the surface normals give no information. 【待补：强度残差的具体定义、强度的校正或标定方式、权重设置】 Second, we enable the intensity residual only in the directions judged degenerate. We do this so that the behavior in ordinary scenes stays the same as in the original system, and the extra term acts only where the geometric constraint is missing. 【待补：退化方向的判定方法】 【待补：普通场景下行为不变的验证结果】

**Evidence.** We evaluated the method on self-collected data from three tunnels totaling 4.2 km, using one LiDAR model. Against the same system without the intensity residual, the drift along the axis fell from 1.9% to 0.3% of the distance traveled. 【待补：与其他公开方法的对比结果】

**Contributions.**

- We introduce an intensity residual that uses the along-axis variation of wall reflectance to constrain the direction in which point-to-plane matching is degenerate in straight tunnels. This addresses the unconstrained axial direction, and it can be tested by comparing axial drift with and without the residual.
- We apply this residual only in directions detected as degenerate, so that the axial direction is constrained by measurements instead of being left to IMU propagation. This addresses the rapid error growth of methods that only stop the update, and it can be tested by measuring axial drift against traveled distance.
- On self-collected data from three tunnels (4.2 km in total, one LiDAR model), the intensity residual lowers axial drift from 1.9% to 0.3% of traveled distance, compared with the same system without it.

---

**总词数：** 约 695 词（含【】标注，不含小标题；略低于 750 词的目标，补全【待补】内容后会增加）。
**本文的工作首次出现：** 第 2 段末尾（"We therefore add reflectance intensity ... only in directions judged degenerate"），约在全文 33% 处，刚好满足领域期刊"前三分之一"的要求。

## 修改说明表

| 改了哪里 | 为什么改 | 对应要求 |
|---|---|---|
| 删掉"With the rapid development of robotics and autonomous driving..."，改为从隧道巡检、无卫星定位、墙面几何不变写起 | 原开头是空泛的领域背景，不涉及具体问题 | 结构 1 |
| 第 2 段写明条件（直隧道几乎无轴向法向量）、失败（沿轴滑动，优化器仍显示收敛）、代价（只靠 IMU，误差快速增长）、原因（匹配代价在轴向无约束） | 原文只写"性能会下降""有待提高"，没有条件、失败和原因 | 结构 2 |
| 在第 2 段末尾加入本文做法（用反射强度补轴向约束，只在退化方向启用） | 原文到第 3 段才提出做法；现在放在前三分之一以内 | 结构 5 |
| 删掉"Some works have tried... not satisfactory"，改成两类方法：不处理退化的、能检测退化的，每类写明能做到什么、差在哪 | 原文没有具体说明现有方法 | 结构 3 |
| 最接近的工作位置留【待补】，并写出与它们的差别（它们让 IMU 推算该方向，本文用测量约束） | 清单中具体论文未查清，不能编造 | 结构 4；内容 2、6 |
| 两个设计后各加一句理由（强度残差针对轴向无约束；只在退化方向启用针对"普通场景行为不变"） | 原文只列出设计，没有说明针对什么不足 | 结构 6 |
| 原三条贡献（强度残差、退化检测模块、紧耦合框架）改写为 3 条，各自对应一处不足，并注明如何检验 | 原"退化检测模块""紧耦合"在清单里没有证据；原贡献无法被检验 | 结构 7；内容 5 |
| 删除"state-of-the-art""very robust""several datasets" | 清单中没有公开方法对比和多数据集的依据 | 内容 1、3 |
| 加入 1.9% → 0.3%、三条隧道 4.2 km、同一系统不加强度残差的对比，并注明"one LiDAR model" | 这是清单中已有的证据；"只测过一款激光雷达"用来限定结论，不单列局限段 | 内容 1、7 |
| 删除"The rest of this paper is organized as follows" | 没有刊物惯例要求 | 结构 8 |
| 首次出现时解释 LIO、point-to-plane 扫描匹配、反射强度、强度残差 | 核心术语需要一句话解释 | 内容 4 |
| 强度残差的具体形式、退化判定方法、"普通场景不变"的验证都标【待补】，且未写入贡献 | 清单未写明，不能推断，也不能当作贡献 | 内容 2、5、6 |
| 墙面强度均匀时无效的边界未写进引言 | 局限留给讨论部分 | 内容 7 |
| 贡献里没有使用"首次"等词 | 清单中没有依据 | 内容 3 |

## 待补与引用清单

**【待补】**

1. 最接近的一两篇"检测到退化后停止更新退化方向"的具体论文，及其检测方式和处理方式（第 3 段）。
2. 与上述论文的具体差别，须在查清论文后确认（第 3 段）。
3. 强度残差的具体定义、强度的校正或标定方式、权重设置（第 4 段）。
4. 退化方向的判定方法（第 4 段）。
5. 普通场景下行为不变的验证结果（第 4 段）。验证后可以单独写成一条贡献。
6. 与其他公开方法的对比结果（第 5 段）。有结果后可以写进贡献，并才能考虑使用"优于"等表述。

**【引用】**

1. LOAM、LIO-SAM、FAST-LIO2 的原始论文（第 1 段）。
2. 不处理退化的 LIO 方法（第 3 段）。
3. 基于退化检测的 LiDAR 里程计或配准方法（第 3 段）。
