下面是润色后的引言版本：

Simultaneous localization and mapping (SLAM) is a cornerstone capability for robotics and autonomous driving. Among its variants, LiDAR-inertial odometry (LIO) has become particularly important: LiDAR provides accurate range measurements, while the inertial measurement unit (IMU) supplies high-rate motion information that compensates for motion distortion and bridges the gaps between scans. Representative systems such as LOAM, LIO-SAM, and FAST-LIO2 have demonstrated strong performance on public benchmarks.

Despite this progress, existing LIO methods remain fragile in complex, real-world environments. In degenerate scenarios such as long tunnels, where geometric structure is scarce along the direction of travel, scan matching becomes under-constrained and estimation accuracy can degrade significantly. Several prior works have addressed this issue, but their gains in robustness remain limited, leaving a gap between benchmark performance and the reliability required for deployment.

To address this gap, we propose a robust LiDAR-inertial odometry framework with two key contributions. First, we introduce an intensity-based residual that exploits LiDAR return intensity as an additional cue, providing constraints where geometry alone is insufficient. Second, we design a degeneracy detection module that identifies unreliable motion estimates online. Both components are tightly coupled within a unified estimation framework, so that degeneracy awareness and the intensity residual jointly inform the state estimate. Extensive experiments on multiple datasets demonstrate that the proposed method achieves state-of-the-art accuracy and robustness.

The remainder of this paper is organized as follows. Section II reviews related work. Section III presents the proposed method. Section IV reports the experimental results. Section V concludes the paper.

---

修改说明（供参考）：

1. 开头句删去了 "has been widely used in many fields" 这类泛泛之词，直接点明 SLAM 在机器人与自动驾驶中的地位，并把 LIO 的重要性落到 LiDAR 与 IMU 的互补性上。
2. 把 "Their accuracy and robustness need to be further improved" 这类弱表述改为明确的问题陈述：退化场景下几何约束不足，导致配准欠约束。这一点是审稿人最关心的动机来源。
3. 把 "the results are still not satisfactory" 改为指出现有工作的局限（改进有限），从而为本文提供明确的空白点。
4. 贡献部分改为完整的句子，并说明两个模块如何耦合，避免 "First ... Second ... Third ..." 的清单式写法。
5. 结尾的 "state-of-the-art" 与 "very robust" 需要量化结果支撑，建议在正文中给出具体指标，并与对应基线比较。

需要你确认的地方：

- 草稿对方法细节描述较少。我在润色时补充了 "作为额外线索" 与 "在线识别不可靠估计" 等表述，请与论文实际实现核对，若不一致请告诉我，我再调整。
- 若目标期刊对引言长度有限制（例如 IEEE T-RO 或 RA-L），可以再压缩第一段的综述性内容。
