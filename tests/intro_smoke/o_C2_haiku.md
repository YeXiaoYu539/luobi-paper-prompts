## 重写后的引言

Inspection robots that patrol tunnels and long corridors have no satellite positioning, and along the direction of travel the wall geometry barely changes from one section to the next. LiDAR-inertial odometry (LIO), which fuses LiDAR scans with inertial measurement unit (IMU) data to estimate motion, is a common solution for such robots. Its scan matching is typically point-to-plane: each scan point is matched to a local plane, and the residual is the point's distance to that plane. In a straight tunnel, almost no surface normal points along the tunnel axis, so the matching places no constraint on motion along that axis, and the estimate can slide forward and backward while the optimizer still reports convergence. Existing LIO methods fall into two groups. The first does not treat degeneracy, the condition in which the geometry leaves some motion directions unconstrained [引用：LiDAR里程计退化问题的文献], and keeps updating every direction, so the axial error accumulates without any warning. The second detects degeneracy and stops updating the flagged direction, which avoids wrong corrections, but that direction is then propagated by the IMU alone, and its position error grows rapidly over time. In a tunnel, therefore, existing methods either drift undetected or detect the drift but leave it uncorrected. We address this with the observation that the reflectance intensity of the tunnel wall, the strength of the returned laser signal, varies along the axis because of joints, paint markings and stains [引用：利用LiDAR反射强度进行定位或匹配的文献]. We add an intensity residual 【待补：强度残差的具体构造】 that supplies the constraint the geometry lacks, and we enable it only in the directions that the degeneracy detector flags 【待补：退化判定的具体判据】, so that behavior in ordinary scenes is expected to remain unchanged 【待补：普通场景下结果不变的实验证据】. Both terms are integrated into a tightly coupled LIO framework 【待补：融合框架的具体形式】.

Related work can be grouped by how it handles degeneracy. Classical LIO systems such as LOAM, LIO-SAM and FAST-LIO2 [引用：LOAM、LIO-SAM、FAST-LIO2原始文献] achieve good performance on public datasets, but they do not model degeneracy and have no mechanism against the axial drift described above. 【待补：这类方法在隧道或长走廊场景中的已有结果，若能获得则补充】 Degeneracy-aware methods [引用：检测退化并停止更新退化方向的LIO或LiDAR SLAM方法] detect the unconstrained directions and avoid corrupted updates, but they leave the flagged direction to the IMU, and its position error grows rapidly over time. The closest works belong to this degeneracy-aware group 【待补：一两项具体论文及其退化处理方式】. Our method differs in that it does not only freeze the flagged direction; it adds a new constraint along that direction from the reflectance intensity.

The main contributions are as follows.

- We propose an intensity residual that constrains motion along the tunnel axis, the direction in which point-to-plane residuals provide no constraint. On three self-collected tunnels totaling 4.2 km, it reduces the axial drift from 1.9% to 0.3% of the travelled distance, compared with the same system without the intensity residual. 【待补：与其他公开LIO方法在同一数据上的对比结果】 The evidence covers one self-owned LiDAR model, and the benefit depends on the wall having reflectance that varies along the axis; a uniform wall, such as a newly painted white wall, is ineffective.
- 【待补：第二条贡献，即退化门控的融合方式；需要门控与全方向启用、或门控与冻结方向之间的对比实验，补齐前不列为贡献】

总词数：约 580 词（英文正文，不含标记）。本文的工作首次出现在第 1 段（第 1 段末尾两句）。

## 修改说明

| 改了哪里 | 为什么 | 对应要求 |
|---|---|---|
| 开头改为隧道巡检场景，删除"With the rapid development..." | 不从泛泛的发展写起，直接交代问题与场景 | 结构1 |
| 删除"many excellent LIO methods"及"good performance"的泛泛叙述，只以 LOAM 等作为现有方法代表并加引用 | 综述不逐篇罗列 | 结构3 |
| 删除"still face many challenges""not satisfactory"，换成条件、失效表现和原因 | 写出具体不足 | 结构2 |
| 现有方法按两类写：不处理退化、检测后冻结方向 | 每类说明能做到什么及与本问题的差距 | 结构3 |
| 最接近的工作单独成句，并说明与本文的差别 | 点名最接近工作 | 结构4 |
| 本文做法移到第 1 段末尾 | 领域期刊要求在前三分之一出现 | 结构5 |
| 强度残差后加"supplies the constraint the geometry lacks"，门控后加"ordinary scenes unchanged" | 每个关键设计附一句理由 | 结构6 |
| 贡献改为列表；删去"state-of-the-art""very robust""extensive experiments on several datasets" | 清单中没有这些依据 | 内容3、结构7 |
| 贡献1给出 4.2 km、1.9% 到 0.3%，并在同一条中限定适用边界 | 可检验、对应不足；边界放在贡献里，不另写局限段 | 结构7、内容7 |
| 第二条贡献暂不成立：清单只有"加强度残差 vs 不加"的对比，没有门控相关的对比 | 标了待补的内容不能写成贡献；但要求是 2 到 5 条，需你补实验或决定是否保留 | 内容5、结构7 |
| 删除"The rest of this paper is organized as follows" | 领域期刊惯例不写 | 结构8 |
| 首次出现的术语各用一句话解释（LIO、IMU、point-to-plane、normal、degeneracy、reflectance intensity） | 便于读者理解 | 内容4 |
| 清单未给出的实现细节（强度残差构造、退化判据、紧耦合形式）标为待补，不自行推断 | 不编造方法细节 | 内容6 |
| 删除"novel robust framework"等说法 | 清单无依据 | 内容3 |
| 篇幅约 580 词，低于约 750 词的目标 | 清单可支撑的内容有限；补齐待补项后可扩充 | 结构8 |

## 待补与引用清单

待补：
1. 普通场景下结果不变的实验证据（第 1 段）
2. 强度残差的具体构造（第 1 段）
3. 退化判定的具体判据（第 1 段）
4. 紧耦合框架的具体形式（第 1 段）
5. 现有方法在隧道或长走廊场景中的已有结果（第 2 段）
6. 最接近的一两项具体论文及其退化处理方式（第 2 段）
7. 与其他公开 LIO 方法在同一数据上的对比结果（第 3 段）
8. 第二条贡献的对比实验，即门控与全方向启用、或门控与冻结方向之间的比较（第 3 段）

引用：
1. LiDAR 里程计退化问题的文献（第 1 段）
2. 利用 LiDAR 反射强度进行定位或匹配的文献（第 1 段）
3. LOAM、LIO-SAM、FAST-LIO2 的原始文献（第 2 段）
4. 检测退化并停止更新退化方向的 LIO 或 LiDAR SLAM 方法（第 2 段）
