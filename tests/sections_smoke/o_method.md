先说明：我读完材料后，认为第 2 件事（整体流程）和第 3 件事（关键设计及理由）在材料里基本找得到，所以没有向你提问，直接写了。缺的内容都用【待补】标出，集中列在最后。

## 第一步：材料检查（简表）

| 项 | 结论 | 出处 |
|---|---|---|
| 1. 输入/输出/目标/符号 | 部分有。输入是 LiDAR 点云和 IMU，输出是无 GNSS 下的位姿估计。没有给出任何符号：状态、残差、海森矩阵、阈值、强度地图都没有符号。 | 引言、方法笔记 |
| 2. 整体流程 | 有。基于 FAST-LIO2 的紧耦合迭代卡尔曼滤波；点到面残差，对其海森矩阵做特征值分解来检测退化；把强度残差的雅可比投影到退化子空间。缺：检测在每次迭代做还是每帧做；强度地图如何建立和更新。 | 方法笔记 |
| 3. 关键设计及理由 | 有。（a）点到面在直隧道轴向无约束且优化器仍显示收敛；（b）强度沿轴线变化，可补轴向约束；（c）只在退化方向启用，普通场景行为不变；（d）与"不更新退化方向"的做法相比，后者该方向只剩 IMU 递推、误差涨得快。缺：阈值如何确定、强度校正为什么需要（笔记只写了做了校正）。 | 方法笔记、文献笔记 |
| 4. 假设与适用条件 | 部分有。无 GNSS；沿轴线有强度变化（接缝、标线、污渍）。实验给出反例：新刷白墙无改善。 | 方法笔记、实验结果 |
| 5. 实现细节/超参数 | 基本没有。只知道基于 FAST-LIO2、用了一款激光雷达。没有阈值、权重、地图分辨率、校正模型等。 | 材料里没有 |

符号一致性检查：
- 没有符号冲突，因为材料里没有符号，下面的符号是我新定义的，请确认。
- "退化方向"在笔记里同时指特征向量方向和"子空间"，我统一为：特征值低于阈值的特征向量张成退化子空间。
- 引言写"state-of-the-art"和"very robust"，但实验里没有和其他开源方法比较，也只用了一款激光雷达。方法部分我没有沿用这些说法，引言建议也改。
- 汇总行（1.9%→0.3%）与按长度加权的三条隧道结果一致（约 1.88% 和 0.28%）。

## 第三步与第四步：方法部分全文

# III. Method

## III-A. Overview

Our system takes LiDAR point clouds and IMU measurements as input and outputs the sensor pose (and the filter state) in environments without GNSS. It is built on FAST-LIO2, a tightly-coupled iterated Kalman filter, and adds two modules: (1) degenerate direction detection, which finds the directions that the point-to-plane residuals do not constrain, and (2) intensity residual construction, which adds a constraint from LiDAR reflectance intensity in those directions only. Fig. 1 shows the data flow: in each filter update, the point-to-plane residuals are built, their Hessian is analysed to find the degenerate subspace, and the projected intensity residual is added to the update together with the original residuals.

【待补：总览图 Fig. 1】建议画成一张从左到右的流程图：左侧输入为 IMU 与 LiDAR 点云；IMU 进入"状态预测"，点云经"点到面残差"进入"迭代卡尔曼更新"；在点到面残差与更新之间插入两个新增模块，"退化方向检测"（输出退化子空间）和"强度残差"（输入强度地图和校正后的强度，经子空间投影后并入更新）；最右侧输出位姿，并有一条箭头把更新后的点云写回地图（点云地图和强度地图）。新增模块用不同颜色标出。【待补：地图更新与每次迭代内的先后顺序，见确认清单】

## III-B. Problem Definition and Notation

At each LiDAR scan, the filter estimates the state x (containing the pose of the sensor; 【待补：完整状态向量的组成，沿用 FAST-LIO2 的定义即可，请确认】). Each LiDAR point p_i is transformed to the map frame using the current state estimate and matched to a local plane in the map. The point-to-plane residual is denoted r_i^geo, and its Jacobian with respect to the state is J_i^geo. The Hessian of the point-to-plane problem is denoted H (【待补：H 的具体定义，例如 H = Σ_i (J_i^geo)^T J_i^geo 的高斯-牛顿近似，材料只写了"点到面残差的海森矩阵"，请确认】). Its eigenvalues are λ_1 ≤ … ≤ λ_n with eigenvectors v_1, …, v_n. The intensity residual of point i is r_i^int with Jacobian J_i^int. The degeneracy threshold is τ.

The goal is to estimate x accurately in environments where the geometry does not constrain motion along some direction, such as a straight tunnel, while leaving the behaviour unchanged in ordinary scenes.

## III-C. Why Point-to-Plane Matching Fails Along the Tunnel Axis

A point-to-plane residual constrains the sensor only along the normal of the matched plane. In a straight tunnel, almost no plane normal points along the tunnel axis. The axial direction is therefore unconstrained, and the estimate can slide forward or backward along the axis. The optimizer still reports convergence, so the failure cannot be detected from convergence alone. This is why an explicit degeneracy detection step is needed.

## III-D. Degenerate Direction Detection

*Why it is needed.* Because convergence does not reveal the failure (Section III-C), we need a test on the constraint structure itself.

*How it works.*
1. Compute the Hessian H of the point-to-plane residuals.
2. Perform an eigenvalue decomposition of H.
3. Mark every eigenvector v_k whose eigenvalue λ_k is below the threshold τ as a degenerate direction.
4. Let V_d = [v_k : λ_k < τ] collect the degenerate directions, and let P = V_d V_d^T be the projector onto the degenerate subspace (【待补：材料写的是"把雅可比投影到退化子空间"，P 的具体形式，以及是否只考虑平移部分的特征向量，请确认】).

*What it gives and what it costs.* The detection identifies which directions lack geometric constraint in the current scan. Its result depends on τ, whose value and selection are 【待补：τ 的取值及确定方式】. Detection quality for the cases other than straight tunnels was not evaluated.

## III-E. Intensity Residual

*Why it is needed.* A simple remedy is to stop updating the degenerate direction after detection (solution remapping, Zhang et al., ICRA 2016). This avoids wrong corrections, but the degenerate direction then relies on IMU propagation alone, and the error grows quickly. Instead, we look for an extra measurement in that direction. In tunnels, wall seams, markings and stains make the reflectance intensity change along the axis, which gives such a measurement.

*How it works.*
1. Correct the measured intensity of each point for range and incidence angle (【待补：校正模型的具体公式，例如校正函数形式与参数，材料只说"按距离和入射角做了校正"】).
2. Project the point of the current scan into the intensity map (【待补：强度地图的存储形式、分辨率、建图与更新方式，以及强度如何从地图中取值，如最近邻或插值】).
3. Take the difference between the corrected intensity of the point and the map intensity as the residual r_i^int, with Jacobian J_i^int (【待补：该雅可比的计算方式】).

*What it gives and what it costs.* The residual adds a constraint along the axis wherever intensity varies. It cannot help where intensity does not vary: on a freshly painted white wall segment, we observed no improvement (Section V). Additional costs, such as the computation time, were 【待补：未提供运行时间数据】.

## III-F. Restricting the Intensity Residual to Degenerate Directions

*Why it is needed.* If the intensity residual were applied in all directions, it would change the behaviour of the system in ordinary scenes, where the geometry is already sufficient, and intensity measurements could then interfere with well-constrained directions. 【推测的理由，需确认：强度测量噪声较大，可能干扰已有良好几何约束的方向；材料只写了"普通场景下系统行为不变"。】

*How it works.* The Jacobian of the intensity residual is projected onto the degenerate subspace:

J̃_i^int = J_i^int P.

This formula computes the part of the intensity Jacobian that acts on the degenerate directions; P is the projector defined in Section III-D. If no direction is detected as degenerate, P = 0 and the intensity residual has no effect.

*What it gives.* In an ordinary outdoor scene (campus, 2.0 km), the drift is 0.4% with and without the intensity residual, which is consistent with this design.

## III-G. Tightly-Coupled Update

The point-to-plane residuals r_i^geo (with Jacobians J_i^geo) and the projected intensity residuals r_i^int (with Jacobians J̃_i^int) are used together in the update step of the iterated Kalman filter. 【待补：联合更新的具体公式，包括两类残差的噪声协方差/权重、与 FAST-LIO2 更新式的关系，以及退化检测是在每次迭代内进行还是每帧一次】

## III-H. Assumptions and Applicability

1. The scene has no GNSS and the sensor moves in a corridor-like environment where wall geometry is nearly unchanged along the direction of travel (tunnels, long corridors).
2. The intensity varies along the axis (seams, markings, stains). Without such variation, the intensity residual gives no constraint; on a freshly painted white wall, no improvement was observed.
3. The method was tested with one LiDAR model only. 【待补：型号及强度输出的特性】 Transfer to other LiDARs, whose intensity responses differ, has not been tested.

## III-I. Implementation Details

【待补：以下参数材料中均未提供，请给全】
- Base system: FAST-LIO2 (version and modifications).
- LiDAR model, IMU model, scan rate, and sensor extrinsics.
- Degeneracy threshold τ.
- Intensity correction model and its parameters.
- Intensity map: resolution, data structure, update rule.
- Weight/covariance of the intensity residual.
- Number of filter iterations and convergence criterion.
- Hardware and software platform used for the experiments.

## 符号表

| 符号 | 含义 | 首次出现 |
|---|---|---|
| x | 滤波器状态（含传感器位姿） | III-B |
| p_i | 第 i 个 LiDAR 点 | III-B |
| r_i^geo, J_i^geo | 点到面残差及其对状态的雅可比 | III-B |
| H | 点到面问题的海森矩阵（定义待补） | III-B |
| λ_k, v_k | H 的第 k 个特征值与特征向量 | III-B |
| r_i^int, J_i^int | 强度残差及其雅可比 | III-B |
| τ | 退化判定阈值 | III-B |
| V_d | 退化方向（特征值小于 τ 的特征向量）组成的矩阵 | III-D |
| P | 向退化子空间的投影矩阵 | III-D |
| J̃_i^int | 投影后的强度雅可比 | III-F |

所有符号均为我新定义的，材料里没有原符号。

## 改动说明

1. 材料里没有现成方法部分，我按数据流顺序（总览、问题定义、失效原因、退化检测、强度残差、限定到退化方向、联合更新）重新组织。
2. 每个关键设计按"为什么需要、怎么做、带来什么和代价"写，并把"不更新退化方向"的做法放进强度残差的动机里。
3. 局限（新刷白墙无改善、只用一款激光雷达、没有与其他开源方法比较）写进适用条件，没有写成优点；我没有写"state-of-the-art"或"鲁棒"。
4. 补了假设与适用条件，并为所有材料没给的公式和参数留了【待补】，没有自己编公式或数值。
5. 建议你同步修改引言：去掉"state-of-the-art""very robust"，并把"第一、第二、第三"的贡献改得与方法一致。

## 需要你确认的地方

全部【待补】（汇总）：
1. 总览图 Fig. 1（上面给了画法）。
2. 完整状态向量的组成。
3. H 的具体定义，P 的具体形式，是否只用平移分量。
4. 阈值 τ 的取值和确定方式。
5. 强度校正模型（距离、入射角）的公式与参数。
6. 强度地图的存储、分辨率、更新方式，以及取值方式。
7. 强度雅可比的计算。
8. 联合更新公式、两类残差的权重或协方差；退化检测是每次迭代做还是每帧做。
9. 激光雷达、IMU 型号、运行平台、迭代次数等实现细节；运行时间。

我推测的设计理由（请确认或删除）：
- III-F 中"全方向启用强度残差可能让强度噪声干扰已有良好几何约束的方向"，材料只写了"普通场景下行为不变"。
- III-D 中"检测到退化用的是特征值阈值而不是看优化是否收敛"的理由，我据"优化器仍显示收敛"推出，请确认这是你的原意。
