**先读材料：五件事都找到了，所以不提问。**

1. 问题与缺口：隧道、长走廊中沿轴向几何不变，点到面匹配无轴向约束（方法笔记）；现有的 solution remapping 不更新退化方向，只剩 IMU 递推，误差涨得快（文献笔记）；LOAM、LIO-SAM、FAST-LIO2 无专门退化处理（文献笔记）。
2. 核心做法：只在检测为退化的方向上，加入激光反射强度残差（草稿、方法笔记）。
3. 关键设计：海森矩阵特征值分解做退化检测；强度残差按距离和入射角校正后与强度地图比较；残差雅可比投影到退化子空间；基于 FAST-LIO2 的紧耦合迭代卡尔曼滤波（方法笔记）。
4. 验证：三条隧道共 4.2 km，对比同一系统去掉强度残差；另有 2.0 km 校园场景（实验结果）。与其他开源方法的对比：材料里没有（"还没比"）。
5. 结果：隧道合计轴向漂移 1.9% 降到 0.3%；校园场景两者均 0.4%；白墙段无改善；仅用一款激光雷达（实验结果）。
开源地址：材料里没有。

---

## 摘要（领域期刊，约 200 词）

LiDAR-inertial odometry (LIO) drifts in tunnels and long corridors, where wall geometry barely changes along the travel direction. Point-to-plane matching then leaves that direction unconstrained, and the estimate slides back and forth even though the optimizer reports convergence. Existing degeneracy handling stops updating the degenerate direction, which avoids wrong corrections but leaves only IMU propagation there, so error grows quickly. We constrain exactly those directions with LiDAR reflectance intensity. Degenerate directions are detected by eigenvalue decomposition of the point-to-plane Hessian. An intensity residual, computed against an intensity map after range and incidence-angle correction, is projected onto the degenerate subspace, so behavior in non-degenerate scenes is unchanged. The residual is integrated into a tightly-coupled iterated Kalman filter built on FAST-LIO2. In three tunnels totaling 4.2 km, axial drift falls from 1.9% to 0.3% of travelled distance, compared with the same system without the intensity residual. On a 2.0 km outdoor campus sequence both variants reach 0.4%, so normal operation is not affected. No improvement was observed on a freshly painted white wall segment, and all tests used a single LiDAR. 【待补：代码或数据的公开地址，如有】

（总词数：约 178 词，不含【待补】）

## 改动说明

1. 在你的草稿上补入现有办法的缺口（只做不更新的处理会让该方向只剩 IMU 递推），原稿只写了隧道里为什么退化。
2. 补入三个关键设计（特征值检测、校正后的强度残差、投影到退化子空间）和 FAST-LIO2 框架，原稿只有一句带过。
3. 结果加上比较对象（去掉强度残差的同一系统），并补入校园场景无变化的结果，避免读成普遍结论。
4. 写入白墙段无改善、仅用一款激光雷达这两个限制。
5. 缩写 LIO 首次出现时写全称；未使用"novel""robust"等词；没有写未来工作。

## 需要你确认

- 【待补】代码或数据的公开地址：材料里没有。
- 推断内容：
  - "estimate slides back and forth even though the optimizer reports convergence"，来自方法笔记"估计会前后滑，但优化器还是显示收敛"，是我的英文转述。
  - "so normal operation is not affected"，由校园场景两者都是 0.4% 推出，只在这一个 2.0 km 场景下成立。
  - "long corridors"，来自方法笔记的场景描述，但实验只有隧道，若不想让读者期待走廊结果，可删去。
  - "Existing degeneracy handling stops updating..."，只依据 Zhang 等人 2016 一篇的描述，我写成了一类办法，请确认能代表你想对比的办法。
  - 白墙段的限制我放进了摘要。若你不想在摘要里写，可删最后一句前半，但建议保留，审稿时更稳妥。
- 摘要没有和其他开源方法的对比，材料也说"还没比"。RA-L 审稿很可能会要求，建议投稿前补上，再据此更新结果句。
