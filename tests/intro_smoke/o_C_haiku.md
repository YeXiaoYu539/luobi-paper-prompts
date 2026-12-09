# 重写后的引言

Inspection robots that operate in tunnels and other long corridors must localize without satellite positioning. In such environments, the walls along the direction of travel look almost the same from one position to the next, so the geometry of the surroundings carries little information about how far the robot has moved.

LiDAR-inertial odometry (LIO) estimates the sensor motion by fusing LiDAR scans with measurements from an inertial measurement unit (IMU). Most LIO systems register each new scan against the local map by point-to-plane scan matching, which penalizes the distance between each scan point and the plane fitted to its nearby map points. Representative systems such as LOAM, LIO-SAM and FAST-LIO2 have achieved good results on public datasets 【引用：LOAM、LIO-SAM、FAST-LIO2 原始文献】.

These methods, however, rely on the geometry to constrain every direction of motion, and this assumption fails in tunnels. Degeneracy refers to the case where the geometry constrains the motion in only some directions. Existing LIO methods handle degeneracy in one of two ways. Conventional methods do not treat it explicitly. In a straight tunnel, almost no surface normal points along the tunnel axis, so the point-to-plane residuals provide no constraint on motion along that axis. The estimate then slides forward or backward along the axis, while the optimizer still reports convergence, so the error is not flagged. The second group detects degeneracy and stops updating the degenerate direction. This prevents the wrong correction, but the state in that direction is then propagated by the IMU alone, and the position error grows quickly with time. The first group therefore fails silently, and the second avoids the silent error only at the cost of rapid drift in the degenerate direction 【引用：点到面扫描匹配及退化环境下 LiDAR SLAM/LIO 的相关文献】.

The method closest to ours is 【待补：最接近的一两项工作的名称与出处】, which detects degeneracy and then stops updating the degenerate direction 【引用：检测退化后冻结退化方向的 LIO 方法】. Our method differs in that it does not stop at suppressing updates. It supplies a new constraint in the degenerate direction.

Our key observation is that the reflectance intensity of tunnel walls, which is the strength of the LiDAR return for each point, varies along the tunnel axis because of joints, painted markings and stains 【引用：利用激光反射强度进行定位的相关文献】. Where the geometry gives no constraint, this variation can provide one. We add an intensity-based residual to the LIO formulation, so that it acts on the along-axis direction that the geometric residuals leave unconstrained. The residual is integrated into the framework 【待补：框架的耦合方式（是否紧耦合）及整体框架概述】. Applying the intensity residual everywhere would change the behavior of the system in ordinary scenes, where the geometry is already informative. We therefore enable it only in the directions judged to be degenerate 【待补：退化判定的方法】. Ordinary scenes keep the original behavior, and degenerate directions receive an intensity constraint instead of being frozen.

We evaluate the method on 4.2 km of self-collected data from three tunnels. Compared with the same system without the intensity residual, the along-axis drift is reduced from 1.9% to 0.3% of the distance travelled. A comparison with other public methods is 【待补：与其他公开方法的对比及结果】.

The approach depends on variation in wall reflectance. It gives no benefit where the reflectance is uniform, such as freshly painted white walls. All experiments were conducted with one LiDAR model.

The main contributions of this work are as follows:

1. An intensity-based residual that constrains motion along a tunnel axis where point-to-plane matching provides no constraint. On 4.2 km of tunnel data, it reduces along-axis drift from 1.9% to 0.3% of the distance travelled, compared with the same system without the residual.
2. A degeneracy-gated activation strategy that enables the intensity residual only in the directions judged degenerate. This replaces the freezing of updates in those directions and keeps the original behavior in ordinary scenes 【待补：非退化场景下的验证结果，以及与始终启用强度残差的对比】.

---

# 修改说明

| 改了哪里 | 为什么改 | 对应要求 |
|---|---|---|
| 删除 "With the rapid development of robotics..." 开头，直接写场景与问题 | 不从泛泛的发展写起，开头交代问题和场景 | 结构 1 |
| LIO 与点到面扫描匹配的定义 | 核心术语首次出现时用一句话解释 | 内容 4 |
| 删除 "Some works have tried... not satisfactory" | 原文的不足是模糊的，改为按类别写出条件、失败与原因 | 结构 2、3 |
| 两类方法分别写出条件、失败或代价、原因 | 综述按类别写，每类说明能做到什么、与本文问题的差距 | 结构 2、3 |
| 新增"最接近的工作"段 | 点名最接近的工作，并用一两句话说明差别 | 结构 4 |
| 方法在第三段出现（约前三分之一） | 领域期刊要求本文做了什么在前三分之一内出现 | 结构 5 |
| 强度残差与"只在退化方向启用"两个设计后各加一句理由 | 说明每个设计针对哪一点不足 | 结构 6 |
| 删除 "state-of-the-art"、"very robust"、"extensive experiments" | 清单中没有依据，不能使用这些词 | 内容 3 |
| 删除 "The rest of this paper is organized as follows" | 领域期刊不要求此段 | 结构 8 |
| 贡献由 "we design..." 改为 2 条可检验的贡献，并对应前文不足 | 贡献需可被实验检验，并能对上一处不足 | 结构 7 |
| 增加适用边界一段 | 清单中的边界（反射强度均匀时无效、单一激光雷达）需如实说明 | 内容 1 |
| 数字（4.2 km、1.9%、0.3%）仅取自清单 | 不新增实验结果或数字 | 内容 1 |
| 新增耦合方式、退化判定方法等【待补】 | 这些内容在原引言和清单中都没有，不能编造 | 内容 2 |

---

# 待补清单

1. 【待补：最接近的一两项工作的名称与出处】（检测退化后冻结退化方向的方法）
2. 【待补：退化判定的方法】（本文如何判断某个方向退化）
3. 【待补：框架的耦合方式（是否紧耦合）及整体框架概述】
4. 【待补：与其他公开方法的对比及结果】
5. 【待补：非退化场景下的验证结果，以及与始终启用强度残差的对比】

# 引用清单

1. 【引用：LOAM、LIO-SAM、FAST-LIO2 原始文献】
2. 【引用：点到面扫描匹配及退化环境下 LiDAR SLAM/LIO 的相关文献】
3. 【引用：检测退化后冻结退化方向的 LIO 方法】（与待补 1 对应，填入具体文献后两处统一）
4. 【引用：利用激光反射强度进行定位的相关文献】
