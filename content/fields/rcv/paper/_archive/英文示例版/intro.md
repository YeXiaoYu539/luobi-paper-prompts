---
id: paper-intro
title: 引言
status: 草稿 v0.3（一个提示词；只在自写样稿上试跑过，未经真实稿件测试）
适用范围: 工科与计算机方向的方法、系统类论文
依据: findings/intro_findings.md（37 篇高引论文的引言标注、9 份公开评审）
---

# 引言

```page
lead: 把提示词连同你的材料一起交给智能体。它**先读材料**，缺关键信息**才问你**，然后改好或写好引言。
meta: 依据 37 篇高引论文 | 9 份公开评审 | 草稿 v0.3
desc: 把提示词连同你的材料一起交给智能体：它先读材料，缺关键信息才问你，然后改好或写好论文引言。
ref: 粘贴一两篇目标期刊上你想模仿的论文的引言
ev_intro: 提示词里的每条规则，都对应高引论文里的一个统计。
ev_em: 37 篇高引论文
```

把下面的提示词连同你的材料一起交给智能体，它会先读材料，缺关键信息才问你，然后改好或写好引言。

## 提示词

提示词里用【】括起来的部分换成你自己的内容。材料有多少给多少：现有引言、摘要、方法和实验部分、结果表、文献笔记都可以。

```prompt id=intro
请帮我修改或重写论文的引言。

我的材料
【粘贴或上传你手头的材料。如果你的智能体能读取文件，也可以直接写文件夹路径】

投稿去向：【期刊或会议的名称；不确定可以写"会议""领域期刊""综合类期刊"之一】
参考论文：【可选。贴一两篇目标期刊上你想模仿的论文的引言；没有就删掉这一行】

第一步：先读材料，不要急着写
从材料里找出六件事，每件注明出处，或标明"材料里没有"：
1. 研究的问题和场景。
2. 现有办法分哪几类。
3. 现有办法的具体不足：哪类办法、在什么条件下、出现什么失败或代价、原因是什么。
4. 最接近本文的一两项工作，以及本文与它们的差别。
5. 本文的做法和两三个关键设计。
6. 最能说明问题的结果：数字、验证条件、比较对象。
同时判断论文类型：新方法、系统、在已有工作上改进、对比分析。

第二步：只问缺的
只有当第 3、4、5 件事在材料里找不到时才问我，因为它们决定引言怎么写。最多问三个问题，一次问完，然后等我回答。每个问题只问一件事，一句话问完，能给选项就给选项，不要附带其他确认事项。
其余缺的内容不用问，写的时候用【待补】标出。六件事都能找到就不要提问，直接进入第三步。

第三步：写引言
我给了现有引言时，在原稿基础上改：问题只在局部就只改局部，结构有问题就重排，并保留我原稿里正确的内容和术语。没有现有引言就从头写。语言与我的材料一致。

结构
1. 开头两三句交代具体的问题和场景。不从"随着某某的快速发展"写起。
2. 前两段之内讲到现有办法的具体不足，写出条件、失败或代价、原因。
3. 现有工作按类别写，每类说明做到了什么、离本文的问题差在哪。不逐篇罗列。
4. 点名最接近的一两项工作，用一两句话说清差别。
5. 讲完不足的那一段末尾，就用一两句话说出本文的做法，细节放到后面展开。
6. 每个关键设计后面跟一句理由，说明它针对哪一点不足。
7. 贡献写 2 到 5 条，3 条为宜。每条能被实验检验，并能对上前面的一处不足。
8. 适用范围写成限定条件，例如在什么场景、什么设备上验证。不在引言里展开局限，局限留给讨论部分。
9. 按投稿去向调整：
   - 会议：约 750 词，现有工作从简，可以多讲方法要点。
   - 领域期刊：约 750 词，贡献用列表。
   - 综合类期刊：约 1000 词，背景要让外行读懂意义，现有工作融进引言，贡献写在段落里。
   不写"本文其余部分安排如下"，除非参考论文里有。给了参考论文时，篇幅、段落安排和贡献的写法以参考论文为准。

表达
1. 批评现有工作时先承认它做到了什么，再讲不足，并且讲到原因。
2. 用数字和条件代替形容词。"首次、最先进、显著、鲁棒、通用"只有在材料里有依据时才用，并写明条件。
3. 立论依赖的术语第一次出现时用一句话解释，之后叫法保持一致。
4. 是改进型工作就直说新增了什么，不包装成全新的范式。
5. 一句话说一件事，不堆砌修饰语。

底线
1. 数字、数据集、实验结果和参考文献只能来自我的材料。材料里没有而引言需要的，用【待补：需要什么】标出；需要引用的地方用【引用：哪类文献】标出。不要编造。
2. 标了【待补】的内容不能写成贡献或结论。
3. 材料里没有写明的实现细节，不要自己推断。
4. 不改变我原稿的技术含义。

第四步：交付
1. 引言全文，末尾注明总词数。
2. 改动说明，不超过五条，每条一句话。
3. 需要我确认的地方：全部【待补】和【引用】，以及你根据材料推断出来、而不是材料里明说的内容。
```

```prompt-short id=intro
请帮我修改或重写论文引言。先读我给的材料，找出问题与场景、现有办法的具体不足、最接近的工作、本文做法和关键结果；只有具体不足、最接近的工作、本文做法在材料里找不到时才问我，最多三个问题。然后写：前两段内讲清具体不足，点名最接近的工作并说明差别，尽早说出本文做法，贡献 2 到 5 条且每条对上一处不足。数字和文献只能来自我的材料，缺的标【待补】，不要编造。最后列出改动说明和需要我确认的地方。投稿去向：【名称】。材料：【粘贴】
```

## 它会做什么

1. **读材料**：从你给的东西里认出研究问题、现有工作的不足、本文的贡献和关键结果。
2. **只问缺的**：关键信息找不到才问，最多三个问题。材料齐全就不问。
3. **照高引论文的写法来写**：缺口写具体，尽早说出本文做了什么，贡献逐条对上不足。
4. **交代清楚**：告诉你改了什么，哪些地方需要你补充或确认。

## 用完后自己核对三件事

1. 每个数字、数据集名称和参考文献，都确实来自你自己。
2. 所有【待补】和【引用】都已填上或删掉。
3. 它“推断”出来的内容，与你的实际工作相符。

## 写法依据

页面上的比例条（规则 | 做到的篇数 | 总篇数），前四条默认显示：

```meters
缺口写具体：哪类方法、什么条件、出什么问题|33|37
先讲缺口，再讲本文|34|36
贡献明确写出，最常见是 3 条|34|37
每条贡献对上前面的一处不足|29|37
点名最接近的工作，说清差别|27|37
引言过半之前说出本文做了什么|23|37
写了“本文其余部分安排如下”|4|37
```

```quote
12|27|公开评审里，审稿人针对引言的 27 条批评中，有 12 条是**“贡献不清”**或**“与现有工作的区别不清”**。
```

```caveat
样本来自机器人与智能系统方向，2022 到 2025 年发表。这些数字说明高引论文通常这样写，不代表这样写就会被录用。篇幅参考：会议和领域期刊的引言约 750 词，综合类期刊约 1000 词。
```

公开评审里，审稿人针对引言的 27 条批评中，"贡献不清"和"与现有工作的区别不清"合计 12 条，其次是"说过头"4 条和"核心术语没定义"3 条。提示词的结构规则第 4、7 条和表达规则第 2、3 条针对的就是这几类。

"表达"部分的五条来自标注时记录的"新手易错而高引论文做对的地方"，是定性观察，没有统计数字。

## 前后对比

示例为说明而虚构，方法和数字都不是真实结果。

**修改前**

> ~~With the rapid development of robotics, SLAM has attracted increasing attention and has been widely used in many fields.~~① LiDAR-inertial odometry is one of the most important techniques. However, ~~existing methods still face many challenges in complex environments, and their accuracy and robustness need to be improved.~~② To solve these problems, we propose ~~a novel robust LiDAR-inertial odometry framework.~~④ Extensive experiments show that our method ~~achieves state-of-the-art performance.~~⑤

**修改后**

> ==Inspection robots in tunnels and long corridors must localize without GNSS, in places where the walls look the same along the direction of travel.==① LiDAR-inertial odometry is the usual choice, yet scan matching constrains motion only through surface normals. ==In a straight tunnel almost no normals point along the axis, so the estimate slides forward or backward while the optimizer still reports convergence.==② ==Degeneracy-aware methods== 【引用】⑥ ==detect this case and stop updating the affected direction. This prevents wrong corrections, but it hands that direction to the IMU alone, and the position error then grows quadratically with time.==③
>
> We keep the tunnel axis observable instead of giving it up. ==Our key observation is that reflectance intensity varies along the axis even when geometry does not==④: joints, markings and stains leave a texture that scan matching ignores. We add an intensity residual that is activated only in the directions flagged as degenerate, so behaviour in ordinary scenes is unchanged. In three tunnels totalling 4.2 km, ==drift along the axis falls from 1.9% to 0.3% of the distance travelled.==⑤

改了什么（标号 | 原稿 | 改成；原稿留空表示原稿没有）：

```notes
1 | 空泛的开头 | 换成具体的场景
2 | 面临许多挑战 | 写出在什么条件下、出什么问题、为什么
3 |  | 点名最接近的做法，先肯定再讲代价
4 | 新颖的鲁棒框架 | 换成一句核心观察，设计后面跟着理由
5 | 最先进的性能 | 换成一个带条件的数字
6 | =文献位置用占位符 | 不编造参考文献
```

## 待办

- 用真实稿件测试：同一份稿件分别用"帮我润色引言"和本页提示词，在两三种智能体上各跑一遍，比较结果。
- 上一版的八个分步提示词存在 `content/_archive/intro_v0.2_eight_prompts.md`，其中"模拟审稿"以后可以作为进阶内容。
