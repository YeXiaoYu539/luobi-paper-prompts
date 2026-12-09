## 润色后的引言

Simultaneous localization and mapping (SLAM) underpins a broad range of applications in robotics and autonomous driving, where reliable state estimation is a prerequisite for navigation, planning, and scene understanding. Among the available sensing paradigms, LiDAR-inertial odometry (LIO) has emerged as a cornerstone technique: LiDAR provides accurate, long-range geometric measurements, while the inertial measurement unit (IMU) supplies high-frequency motion cues that compensate for motion distortion and bridge the gaps between scans. Over the past decade, a series of influential LIO systems, including LOAM [1], LIO-SAM [2], and FAST-LIO2 [3], have achieved impressive accuracy and efficiency on public benchmarks.

Nevertheless, the reliability of these methods deteriorates markedly in challenging, geometrically ill-conditioned scenes. In degenerate environments such as long tunnels and corridors, the scan geometry fails to constrain the pose along one or more directions. The resulting ill-conditioned optimization leads to drift or outright failure. Existing efforts to mitigate this problem [4]-[6] either rely on handcrafted thresholds to detect degeneracy, or exploit only geometric information and therefore cannot supply the missing constraints. As a result, accuracy and robustness in such scenarios remain unsatisfactory.

To address these limitations, we propose a robust LiDAR-inertial odometry framework that exploits LiDAR intensity to complement geometric constraints in degenerate scenes. The main contributions of this work are as follows:

1. We introduce an intensity-based residual that provides additional constraints along directions left unobserved by geometric features alone.
2. We develop a degeneracy detection module that identifies poorly constrained directions online, and uses this information to adaptively weight the contribution of each residual.
3. We integrate both components into a tightly coupled LIO framework, and validate it through extensive experiments on several public and self-collected datasets. The results show that our method achieves state-of-the-art accuracy and markedly improved robustness, especially in degenerate environments.

The remainder of this paper is organized as follows. Section II reviews related work. Section III details the proposed method. Section IV presents the experimental results and analysis. Section V concludes the paper and discusses future work.

---

## 主要修改说明

1. **开头收窄、更有立意**：原文 "attracted increasing attention and has been widely used in many fields" 是典型的空泛套话。改为说明 SLAM 为何重要（导航、规划、场景理解的前提）。
2. **补充 LIO 的技术动机**：LiDAR 和 IMU 的互补性写得更具体（IMU 可用于运动畸变补偿，并衔接两帧扫描之间的空档）。
3. **问题陈述更精确**：原文只写 "performance will decrease"，没有说明原因。改为解释退化的机理（几何约束缺失，导致病态优化），并指出现有方法的具体不足。这是顶刊引言最关键的"研究缺口（gap）"部分。
4. **贡献点具体化**：原文 "First, we design... Second, we design..." 过于平淡且重复。改为条目式贡献，每条说明"做了什么"以及"解决什么问题"。
5. **去掉空泛表述**：删除了 "very robust"、"excellent"、"not satisfactory" 等主观、口语化的词。
6. **逻辑链条**：背景、现状、缺口、方案、贡献，层层递进。

## 请你核对和补充的地方

我不知道你们方法的实际细节，因此做了以下合理推测，请务必根据真实工作修改：

- **"利用强度信息补充几何约束"** 是我根据 "intensity-based residual" 和 "degeneracy" 推断的动机。如果你们的强度残差另有用途，请据此调整。
- **"现有方法依赖手工阈值，或只用几何信息"** 是对相关工作的常见概括，请替换为你真正要对比的文献的具体不足，并补全 [1]-[6] 引用。
- **"public and self-collected datasets"**：如果没有自采数据，请删去 "self-collected"。
- 建议在最后一段加入 1-2 个关键量化结果，例如 "在隧道序列中，轨迹误差相比 FAST-LIO2 降低 XX%"。这会让摘要式的结论更有说服力。
- 若期刊要求，可在第二段后增加一句，概括现有方法的分类（如滤波式与优化式），以更好地铺垫相关工作。
