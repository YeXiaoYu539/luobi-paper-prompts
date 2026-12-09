我读完了材料，不需要向你提问：材料里有文献（4 项），本文做法清楚（方法笔记），最接近的工作也有（Zhang 2016）。缺的内容我用【待补】和【引用】标出。

## 第一步：读材料的结果

1. 问题与做法
   - 问题：直隧道、长走廊里沿前进方向墙面几何几乎不变，点到面匹配在轴线方向没有约束，估计沿轴线滑动，优化器仍显示收敛（出处：方法笔记、摘要草稿）。
   - 做法：在 FAST-LIO2 的紧耦合迭代卡尔曼滤波上，对点到面残差的海森矩阵做特征值分解来检测退化方向；加入经距离和入射角校正的强度残差，并只在退化子空间内启用（出处：方法笔记）。
2. 材料里的文献
   - LOAM、LIO-SAM、FAST-LIO2：只写了"都没有专门处理退化"，没写各自的做法。
   - Zhang 等 2016（ICRA，solution remapping）：检测到退化后不更新退化方向；好处是不做错误修正，问题是该方向只剩 IMU 递推、误差增长快。
3. 分类（两类）：(a) 没有退化处理的 LIO 框架；(b) 检测退化并限制其影响的方法。
4. 最接近的工作：Zhang 2016。差别：它在退化方向上不更新，本文在该方向上用强度残差补一个约束。
5. 差距：(a) 类在退化场景下轴向无约束；(b) 类的退化方向只剩 IMU 递推。
6. 检查：LOAM、LIO-SAM、FAST-LIO2 在材料里只有"没有处理退化"，没有写做法，所以不能写它们的具体做法。材料里没有任何利用反射强度的文献。

## 第三步：相关工作（草稿）

**II. RELATED WORK**

**A. LiDAR-inertial odometry without dedicated degeneracy handling**

Scan-registration-based LiDAR-inertial odometry estimates motion by matching LiDAR points to a map and fusing the result with IMU measurements. LOAM [LOAM], LIO-SAM [LIO-SAM] and FAST-LIO2 [FAST-LIO2] are widely used representatives of this line, and they perform well on public datasets 【待补：这三篇文献各自的做法，例如特征与地图表示、与 IMU 的融合方式】. None of them contains a dedicated mechanism for degeneracy. In a straight tunnel, almost no surface normal points along the tunnel axis, so point-to-plane residuals leave that direction unconstrained; the estimate can then slide along the axis while the optimizer still reports convergence. Our framework is built on FAST-LIO2 and keeps its tightly-coupled iterated Kalman filter.

**B. Degeneracy detection and handling**

A second group of methods first detects the directions in which the optimization is poorly constrained and then limits their influence on the state estimate. The closest work to ours is the solution remapping of Zhang et al. [Zhang2016], which updates the state only in well-constrained directions and leaves the detected degenerate directions unchanged. This avoids wrong corrections, but in those directions the state is propagated by the IMU alone, so the error grows quickly over a long tunnel. We also detect degenerate directions, by an eigenvalue decomposition of the point-to-plane Hessian, but we do not leave them unconstrained: we add an intensity residual projected onto the degenerate subspace, so these directions still receive a measurement. 【引用：其他退化检测与处理方法，例如正则化、融合其他传感器】

**C. Use of LiDAR reflectance intensity**

【引用：利用反射强度做里程计或定位的方法】【待补：这类方法的共同思路，以及它们在隧道等几何退化场景下的表现；材料里没有这类文献】 Unlike these, our intensity residual is corrected for range and incidence angle and is active only in degenerate directions, so system behaviour is unchanged in ordinary scenes.

（全文约 270 词，含标题和占位符；直接引用的文献 4 篇：LOAM、LIO-SAM、FAST-LIO2、Zhang 2016。远少于 30 篇，是因为材料里只有这 4 篇，不是写作上的取舍。）

## 分类说明

- A 类，无专门退化处理的 LIO 框架：LOAM、LIO-SAM、FAST-LIO2。
- B 类，退化检测与处理：Zhang 2016（solution remapping）。
- C 类，利用反射强度的方法：材料里没有文献，整段是占位。

按"方法思路"分类。A、B 两类是我根据材料推断的。C 类是我自己加的：你的方法核心是强度，审稿人会问强度方法的情况。如果你不想要这一节，可以并入 B。

## 需要你确认的地方

1. 【待补】LOAM、LIO-SAM、FAST-LIO2 各自的做法（A 段）。
2. 【引用】其他退化检测与处理方法（B 段末）。
3. 【引用】和【待补】利用反射强度的方法（C 段，整段）。
4. 推断的分类（A/B/C）是否合适，C 是否保留。
5. 与 Zhang 2016 的差别：写的是"它不更新退化方向，只剩 IMU 递推；本文在该方向用强度补约束"。这来自你的文献笔记。它的检测方法材料里没写，所以我没有拿本文的检测方法和它比较。
6. 我没有写"尚无人使用强度"之类的话，因为材料里没有依据。

## 其他提醒（与相关工作无关，但会影响投稿）

- 引言写"达到最先进性能"，但实验只和"去掉强度残差的自身基线"比，没有和其他开源方法比。相关工作里我没有写比较性的优越声明，引言那句建议改。
- 只用了一款激光雷达，新刷白墙段没有改善（强度无纹理），这是方法的适用边界，建议在局限里写明。
- 引言第二段"Some works have tried to solve this problem"需要补引用，可以对应 B 类。
