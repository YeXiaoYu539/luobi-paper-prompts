## 引言全文

Simultaneous localization and mapping (SLAM) is a basic capability for inspection robots that operate without GNSS, such as robots patrolling tunnels and long corridors. In these settings the robot must localize itself from onboard sensors alone, and any drift in its pose propagates into the map it builds. LiDAR-inertial odometry (LIO) is a common basis for such systems, because LiDAR provides accurate range measurements to nearby surfaces and the IMU supplies high-frequency motion information between scans.

LOAM, LIO-SAM and FAST-LIO2 [【引用：三种方法的原始文献】] are among the most widely used LIO methods, and they perform well on public datasets. These methods match LiDAR points to local planes, so each match constrains motion only through the surface normal at that point. When the surrounding geometry constrains motion in every direction, this is sufficient. It is not sufficient in a degenerate environment, where some motion direction is not observed by the geometry at all. A straight tunnel is the typical case: its walls run parallel to the direction of travel, so almost no normal points along the tunnel axis, and axial motion is left unconstrained.

This degradation is not visible to the estimator. The optimization still converges, and the estimate is accepted even while it slides forward or backward along the axis. In our experiments, a FAST-LIO2-based LIO system drifted by 1.9% of the travelled distance along the tunnel axis over three tunnels totalling 4.2 km.

Degeneracy has been studied directly before. Zhang et al. (2016) analysed degeneracy in optimization-based state estimation and proposed solution remapping, which detects degenerate directions and does not update them. This avoids incorrect corrections, but in those directions the state then depends only on IMU propagation, and the error grows quickly [【待补：误差增长的定量数据】]. LOAM, LIO-SAM and FAST-LIO2 do not treat degeneracy explicitly.

Our work is closest to Zhang et al. (2016), and the difference lies in what happens to the degenerate directions. Their method leaves them without update. Our method keeps them observed by adding a second source of information that does not depend on the geometry.

We propose a LIO framework with an intensity-based residual that is active only in degenerate directions. Reflectance intensity varies along a tunnel because of wall seams, painted markings and stains, so it can supply information along the axis where the geometry gives none. The residual is computed by projecting the points of the current scan onto an intensity map and taking the intensity difference, with intensity first corrected for range and incidence angle. Degeneracy is detected from the eigen-decomposition of the Hessian of the point-to-plane cost: directions whose smallest eigenvalues fall below a threshold are marked as degenerate. The Jacobian of the intensity residual is projected onto this degenerate subspace, so the residual changes the estimate only where the geometry is uninformative, and the rest of the state is still driven by the geometric residual. The framework is built on FAST-LIO2 as a tightly-coupled iterated Kalman filter.

The main contributions of this work are as follows.

- An intensity-based residual that constrains axial motion in tunnels, where point-to-plane matching provides no constraint along the axis.
- A degeneracy detection module based on Hessian eigenvalues, which limits the intensity residual to the degenerate subspace instead of freezing those directions as in solution remapping.
- Experiments on three tunnel sequences (4.2 km in total), where axial drift falls from 1.9% to 0.3% of travelled distance relative to the same system without the intensity residual. On a 2.0 km campus outdoor sequence the drift is 0.4% with or without the residual.

总词数：约 680 词（我的估算，投稿前请用字数工具核对）。

## 改动说明

1. 把原稿按"现有方法"的泛泛描述改为围绕退化方向无约束这一具体不足展开，并点名 Zhang et al. (2016) 作为最接近的工作。
2. 删去 "state-of-the-art"、"very robust"、"extensive experiments on several datasets" 等材料里没有依据的表述，只保留材料中有数字的隧道和校园结果。
3. 把 "novel robust framework" 改为直接说明新增了哪一项（方向性强度残差），不再包装成新范式。
4. 每个关键设计后补一句说明它针对的不足，贡献改为 3 条列表。
5. 没有写 "本文其余部分安排如下"，因为材料里没有参考论文可依据。

## 需确认

- 【引用】：LOAM、LIO-SAM、FAST-LIO2 的原始文献，以及关于退化问题的其他文献（需要时补充）。Zhang et al. (2016) 的题目取自你的材料，格式需按期刊要求整理。
- 【待补】：退化方向上误差增长的定量数据（你的笔记里只有"涨得很快"的定性描述）。
- 材料里没有与其他开源 LIO 方法的对比（你写的是"还没比"），因此引言没有做相对其他方法的优越性声明。若投稿前补了对比，再考虑加入。
- 只用了一款激光雷达，新刷白墙段没有改善。引言没有写这些局限，是否在正文或讨论中说明由你决定。
- 我根据材料把现有方法归为两类（点到面的 LIO 方法，以及退化处理方法）。这个分类是推断的，材料里没有明说。
- 强度地图的构建方式材料里没有写，引言只描述了残差的计算方式，没有展开地图构建。
- 摘要草稿中的 "axial drift" 我按 "占行驶距离的百分比" 理解，与摘要一致；若定义不同请告诉我。
