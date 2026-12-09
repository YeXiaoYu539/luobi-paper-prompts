我先读了材料，六件事都能找到，所以没有向你提问，直接写了引言。

**材料核对（简表）**
1. 问题与场景：隧道、长走廊中无 GNSS 的巡检机器人，沿前进方向墙面几何几乎不变（方法笔记）。
2. 现有办法分类：无专门退化处理的 LIO（LOAM、LIO-SAM、FAST-LIO2）；检测退化后不更新退化方向的方法（文献笔记）。其他类别：材料里没有。
3. 具体不足：点到面匹配只靠法向量约束，直隧道中几乎没有朝轴线的法向量，轴向无约束，估计前后滑动但优化器仍显示收敛；Zhang 等的做法不会错误修正，但该方向只剩 IMU 递推，误差增长快。
4. 最接近的工作：Zhang 等 2016 年 ICRA 的 solution remapping。
5. 关键设计：强度残差；基于海森矩阵特征值的退化检测；仅在退化子空间启用强度残差；基于 FAST-LIO2 的紧耦合迭代卡尔曼滤波。
6. 结果：三条隧道共 4.2 km，轴向漂移由 1.9% 降到 0.3%（基线为同一系统去掉强度残差）；校园 2.0 km 两者均为 0.4%。
论文类型：在已有工作（FAST-LIO2）上改进。

---

## 引言（IEEE RAL，领域期刊，约 750 词，贡献用列表）

Inspection robots that operate in tunnels and long corridors usually have no GNSS, so they depend on LiDAR-inertial odometry (LIO) to estimate their pose. In these places the walls look almost the same along the direction of travel. A LiDAR scan then constrains the lateral and vertical position well, but says little about how far the robot has moved along the axis. In this paper we address the drift of LIO along the axis of such featureless structures.

Widely used LIO systems, such as LOAM [引用], LIO-SAM [引用] and FAST-LIO2 [引用], match each scan to a map with point-to-plane residuals. These systems give accurate estimates on public datasets【待补：数据集名称与对应的结果，若要写明】. However, none of them handles degeneracy explicitly. A point-to-plane residual constrains the pose only along the surface normal of the matched plane. In a straight tunnel, almost no normal points along the axis, so the axial position is unconstrained and the estimate can slide back and forth. The optimizer still reports convergence, because the cost does not change along the unconstrained direction. The system therefore gives no warning that the estimate is unreliable.

A common remedy is to detect degeneracy and then stop the affected direction from being corrected. Zhang et al. [引用: Zhang et al., ICRA 2016] analyse the eigenvalues of the optimization problem and, when a direction is degenerate, leave the state unchanged along that direction (solution remapping). This avoids wrong corrections, but the degenerate direction is then propagated by the IMU alone. IMU integration error grows quickly with time, so in a long tunnel the axial error grows quickly as well. 【待补：其他处理退化的方法类别（例如引入额外传感器或额外约束），材料里没有；如不写可删去此处】

The missing ingredient is a measurement that does constrain the axial direction. We observe that tunnel walls, although geometrically uniform, are not uniform in LiDAR reflectance intensity: seams, painted markings and stains make the intensity vary along the axis. This variation can be used as an additional constraint exactly where geometry fails.

We build on FAST-LIO2 and add three elements. First, we add an intensity residual: each point of the current scan is projected onto an intensity map, and the intensity difference is used as the residual. The intensity is first corrected for range and incidence angle, so that the residual reflects the surface and not the scanning geometry. Second, we detect degeneracy by an eigenvalue decomposition of the Hessian of the point-to-plane residuals; a direction whose eigenvalue is below a threshold is declared degenerate. This answers the problem that the optimizer does not report the loss of constraint on its own. Third, we enable the intensity residual only in the degenerate directions, by projecting its Jacobian onto the degenerate subspace. This keeps the behaviour of the system unchanged in scenes where geometry is sufficient, and it avoids the dependence on intensity where it is not needed. The residuals are fused in the tightly-coupled iterated Kalman filter of FAST-LIO2.

Compared with solution remapping, our method does not leave the degenerate direction to the IMU; it constrains that direction with intensity. The comparison below is made against the same system with the intensity residual removed, which isolates the effect of the intensity constraint. In three tunnels with a total length of 4.2 km, the axial drift decreases from 1.9% to 0.3% of the travelled distance. On a 2.0 km campus sequence without degeneracy, both versions reach 0.4%, so the intensity residual does not change the result in ordinary scenes. We have used a single LiDAR model. We saw no improvement on a section with freshly painted white walls, where intensity gives little variation along the axis. We have not yet compared with other open-source methods【待补：若有与其他开源方法的对比，补在这里；没有则保留这句局限说明】.

The contributions of this paper are as follows:

- We propose an intensity residual, computed against an intensity map after correction for range and incidence angle, that constrains the axial direction where point-to-plane residuals do not.
- We detect degeneracy from the eigenvalues of the point-to-plane Hessian and apply the intensity residual only in the degenerate subspace, integrated into the iterated Kalman filter of FAST-LIO2, so that behaviour in non-degenerate scenes is unchanged.
- We evaluate the method in three tunnels (4.2 km in total), where axial drift falls from 1.9% to 0.3% relative to the same system without the intensity residual, and on a 2.0 km campus sequence, where the result is unchanged at 0.4%.

（全文约 700 词，不含方括号中的标注和贡献列表以外的说明；请以你的排版为准再数一次。）

---

## 改动说明

1. 开头删去"随着机器人与自动驾驶快速发展"，改为直接写隧道、长走廊巡检的具体问题。
2. 把"性能会下降""结果不理想"改写为具体机制：点到面残差缺少轴向法向量，优化器仍显示收敛；Zhang 等的方法留下只靠 IMU 递推的方向。
3. 现有工作按"无退化处理的 LIO"和"检测后不更新"两类写，点名 Zhang 等并说明差别；删去"state-of-the-art""very robust"，因为材料里没有对其他方法的比较。
4. 三个设计各配一句理由，贡献改成可由实验检验的三条，并写明基线是"同一系统去掉强度残差"；局限（单一雷达、白墙无改善、未与其他开源方法比较）如实写入。
5. 删去"本文其余部分安排如下"（没有参考论文要求）。

## 需要你确认

【待补】与【引用】：
- 第二段：公开数据集的结果是否要写，写哪些【待补】。
- 第三段：除 Zhang 等外是否还有别的退化处理类别【待补】。
- LOAM、LIO-SAM、FAST-LIO2、Zhang 等的参考文献【引用】。
- 最后一段与其他开源方法的对比【待补】。

我根据材料推断的内容：
- "巡检机器人依赖 LIO 估计位姿"：由"没有 GNSS"推出。
- "优化器报告收敛是因为代价沿无约束方向不变"：这是对你笔记中"优化器还是显示收敛"的原因解释，请确认。
- "IMU 递推误差随时间增长很快，所以长隧道里轴向误差增长快"：来自你对 Zhang 等的评述。
- "白墙段强度沿轴向变化小"：是我对"新刷白墙没有改善"的解释，材料里没有明说；若不符请删去。
- "强度残差只在需要时启用，避免了对强度的依赖"：由"普通场景行为不变"推出。
- "三条隧道 4.2 km 合计 1.9% 到 0.3%"直接取自你的表格，但"以行驶距离百分比计"的单位是按摘要草稿写的。
