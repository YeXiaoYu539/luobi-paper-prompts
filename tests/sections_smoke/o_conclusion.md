## 第一步：材料里的四件事

1. **本文做了什么**（出处：摘要草稿、方法笔记）：在 FAST-LIO2 基础上的紧耦合迭代卡尔曼滤波中，加入经距离和入射角校正的反射强度残差，并且只在由海森矩阵特征值检测出的退化方向上启用，用来约束隧道轴线方向。
2. **最能说明问题的结果**（出处：实验结果表）：三条隧道共 4.2 km，与同一系统去掉强度残差相比，轴向漂移从 1.6–2.3% 降到 0.2–0.4%（合计 1.9% 到 0.3%）；校园 2.0 km 普通场景两者都是 0.4%，没有变化。
3. **方法的局限**（出处：实验结果末尾几句）：材料里有。(a) 新刷白墙那段没有改善；(b) 只用了一款激光雷达；(c) 没和其他开源方法比。所以第二步不需要向你提问。白墙为什么没改善，材料里没写原因，我在下面作为推测列出。
4. **意义**（出处：方法笔记"场景"一条）：材料里只有应用场景（无 GNSS 的隧道和长走廊巡检机器人），没有作者写的意义论述。结论末句是我根据场景写的，请确认。

**对照摘要：** 摘要已有 1.9% 到 0.3% 的合计数字，结论改用逐序列的范围，并补上摘要没有的"普通场景不变"和局限，避免重复。

**需要先提醒你：** 现有引言说"Extensive experiments on several datasets show that our method achieves state-of-the-art performance"。但你的材料里只有自己的隧道和一条校园序列，也没有和其他方法比较。结论里我没有写这类说法，建议引言也改掉，否则审稿人会拿引言和结论对不上来质疑。

## 第二步

不需要提问，局限已经足够。

## 第三步、第四步

### 结论全文

This paper addressed the lack of constraint along the tunnel axis in LiDAR-inertial odometry by adding a reflectance-intensity residual to point-to-plane matching in a FAST-LIO2-based iterated Kalman filter. The residual uses intensities corrected for range and incidence angle, and it is applied only in the subspace that an eigenvalue test on the point-to-plane Hessian marks as degenerate. In three tunnels totalling 4.2 km, axial drift decreased in every sequence compared with the same system without the intensity residual (from 1.6-2.3% to 0.2-0.4% of distance travelled), and on a 2.0 km campus route both versions reached 0.4%, so behaviour in non-degenerate scenes was unchanged.

The method has limits. It depends on intensity varying along the axis, and on a freshly painted white wall segment we observed no improvement. All data come from a single LiDAR model, so the intensity correction has not been tested on other sensors. The only comparison is this ablation; we have not compared against other open-source LIO methods, including degeneracy-aware ones such as solution remapping, so no ranking among methods is claimed. Future work will repeat the tests on additional LiDARs, benchmark against open-source methods, and 【待补: how to handle walls without intensity texture】. For GNSS-denied inspection robots in tunnels and corridors, the results suggest that intensity can supply a constraint where geometry does not.

（全文约 218 词，含【待补】标记）

### 改动说明

1. 原稿没有结论正文，按 RA-L 的篇幅要求写成两段：成果与结果一段，局限与展望一段。
2. 第一句换了说法（"lack of constraint along the tunnel axis"），不照搬摘要的 "degrades in tunnels"。
3. 结果只带条件回扣：与同一系统去掉强度残差对比，并写明校园场景无变化，没有重复摘要的合计数字。
4. 主动说明比较的范围：只有消融对比，没有和其他方法比，因此不下排名结论；没有用"state-of-the-art"一类的词。
5. 未来工作对应三条局限（其他激光雷达、开源方法对比、白墙）；白墙的做法材料里没有，留作【待补】。

### 需要你确认的地方

**【待补】**
- 未来工作中"如何处理没有强度纹理的墙面"：你打算怎么做？

**我推测的内容（请确认或删除）**
- "It depends on intensity varying along the axis"：这由你的方法笔记推出（接缝、标线、污渍让强度变化），我据此把白墙失效解释为强度缺少变化，但材料里没有写你对白墙失效原因的判断。如果原因不同，请告诉我。
- 局限里把 Zhang 等人的 solution remapping 说成"degeneracy-aware 的开源方法"：材料里只说它是最接近的方法，没说它是否开源，也没有实验。请确认是否改成"including solution remapping"，去掉"开源"的暗示，或者你是否打算和它比较。
- 末句的意义（无 GNSS 的隧道、走廊巡检机器人）只来自你的"场景"笔记，我用了 "suggest" 而不是 "show"。如果你想表达的意义不同，请改。
- "applied only in the degenerate subspace so behaviour is unchanged"：校园序列两者都是 0.4% 支持"精度不变"，但"系统行为完全不变"是方法设计上的说法。我只写了结果层面的"behaviour ... unchanged"，如果想更严谨可改成 "accuracy was unchanged"。
