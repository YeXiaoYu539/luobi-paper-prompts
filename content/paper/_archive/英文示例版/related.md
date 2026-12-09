---
id: paper-related
title: 相关工作
status: 草稿 v0.1（一个提示词；未经真实稿件测试）
适用范围: 工科与计算机方向的方法、系统类论文
依据: data/sections_stats.md（37 篇高引论文的相关工作标注、公开评审）
---

# 相关工作

```page
lead: 相关工作不是文献清单。把提示词连同你的文献和论文材料交给智能体，它把文献**分成几类**，每类讲清**做到了什么、离你的问题差在哪**。
meta: 依据 37 篇高引论文 | 9 份公开评审 | 草稿 v0.1
desc: 把提示词连同文献和论文材料一起交给智能体：它把文献分类，每类讲清做到了什么、离你的问题差在哪。
ref: 粘贴一两篇目标期刊上你想模仿的论文的相关工作部分
ev_intro: 提示词里的规则，对应高引论文相关工作部分的这些统计。
ev_em: 37 篇高引论文
```

把下面的提示词连同你的材料一起交给智能体。最重要的材料是文献：文献列表、BibTeX、读书笔记都可以。智能体只会用你给的文献，不会自己去找。

## 提示词

```prompt id=related
请帮我修改或重写论文的相关工作部分。

我的材料
【粘贴或上传你手头的材料：现有相关工作、引言、方法简介，以及文献列表、BibTeX 或文献笔记。如果你的智能体能读取文件，也可以直接写文件夹路径】

投稿去向：【期刊或会议的名称；不确定可以写"会议""领域期刊""综合类期刊"之一】
参考论文：【可选。贴一两篇目标期刊上你想模仿的论文的相关工作部分；没有就删掉这一行】

第一步：先读材料，不要急着写
从材料里找出五件事，每件注明出处，或标明"材料里没有"：
1. 本文要解决的问题，和本文的做法。
2. 材料里有哪些文献，每篇做了什么。只用材料里写到的内容。
3. 这些文献可以按什么分成两到四类：按方法思路，或按要解决的子问题。
4. 最接近本文的一两项工作，以及本文和它们的差别。
5. 每一类和本文问题之间的差距。
同时检查：有没有文献只出现在列表里、材料里却没写它做了什么。

第二步：只问缺的
只有当以下情况出现时才问我：材料里没有文献；看不出本文的做法；找不到最接近的工作。最多问三个问题，一次问完，然后等我回答。每个问题只问一件事，一句话问完，能给选项就给选项。
其余缺的内容不用问，写的时候用【待补】标出。

第三步：写相关工作
我给了现有相关工作时，在原稿基础上改：只是逐篇罗列的，重新按类别组织；保留我原稿里正确的内容和术语。语言与我的材料一致。

结构
1. 按方法思路或子问题分成两到四类，每类一段，类别多时每类加一个小标题。不逐篇罗列"某某等人提出了……"。
2. 每类第一句概括这类办法的共同思路，接着点几篇代表工作，说它们做到了什么。
3. 每类的最后一两句说明它和本文问题的差距，或本文与它的不同。
4. 最接近本文的一两项工作要点名，用一两句话说清差别。
5. 放在哪里：会议和领域期刊单独成节，放在引言之后；综合类期刊通常不单独成节，融进引言。给了参考论文时以参考论文为准。
6. 篇幅约 600 词、30 篇左右的引用，按材料里的文献数量增减。讲清差距即可，不写成综述，篇幅不要压过本文的贡献。

表达
1. 先承认别人做到了什么，再讲差距，并讲到原因。不贬低别人的工作。
2. 句子以做法为主语（"基于优化的方法……"），少用"某某等人提出"开头。
3. 讲差距要具体：在什么条件下、缺了什么，不写"仍有不足""有待提高"。
4. 本文的叫法、类别名称与引言保持一致。

底线
1. 只引用我材料里的文献，不添加材料之外的文献。需要补文献的地方用【引用：哪类文献】标出。
2. 文献做了什么，只能来自我的材料。材料里只有标题、没写内容的文献，写成【待补：这篇文献的做法】，不要根据标题猜。
3. 不夸大本文和别人的差别。不写"尚无人研究"，除非我的材料里明确说过；不断言别人的方法做不到某件事，除非材料里有依据。

第四步：交付
1. 相关工作全文，末尾注明总词数和引用的文献数。
2. 分类说明：分了哪几类，每类包含哪些文献。
3. 需要我确认的地方：全部【待补】和【引用】，以及你推断出来的分类和差别。
```

```prompt-short id=related
请帮我修改或重写论文的相关工作。先读我给的材料，弄清本文的问题和做法、每篇文献做了什么、能分成哪几类、最接近本文的是哪一两篇；没有文献、看不出本文做法或找不到最接近的工作时才问我，最多三个问题。然后按方法思路分两到四类，每类先概括思路、再点代表工作、最后一两句说明与本文的差距，点名最接近的工作并说清差别，不逐篇罗列。只用我给的文献，文献内容只能来自我的材料，缺的标【待补】，不要编造。最后列出分类说明和需要我确认的地方。投稿去向：【名称】。材料：【粘贴】
```

## 它会做什么

1. **读文献**：从你的文献和笔记里弄清每篇做了什么，以及你的工作要解决什么。
2. **只问缺的**：没有文献、看不出你的做法、找不到最接近的工作时才问。
3. **分类来写**：两到四类，每类讲做到了什么、离你的问题差在哪。
4. **交代清楚**：列出分类和需要你核对的文献。

## 用完后自己核对

1. 每一条引用都是你给的文献，而且文献确实做了文中写的事。
2. 最接近的工作已经点名，差别说得对。
3. 所有【待补】和【引用】都已填上或删掉。

## 写法依据

页面上的比例条（规则 | 做到的篇数 | 总篇数），前四条默认显示：

```meters
每类工作讲完，说明它与本文的差距或不同|34|35
按方法思路或问题分类，不逐篇罗列|30|35
先肯定别人做到了什么，再讲不足|34|35
点名最接近的工作并说明差别|28|35
类别多时加小标题|17|35
```

```quote
4|6|公开评审里针对相关工作的 6 条批评中，2 条嫌它**写成了综述**、篇幅压过贡献，2 条是**说别人没做过、其实做过**或**断言别人不行却没有依据**。
```

```caveat
样本 37 篇，其中 35 篇有相关工作内容。位置：领域期刊 15 篇全部单独成节、放在引言之后；会议 6 篇中 5 篇如此；综合类期刊 16 篇中 12 篇融进引言。篇幅中位数约 640 词，引用约 32 篇。
```

## 前后对比

示例为说明而虚构，方法和数字都不是真实结果。

**修改前**

> ~~Zhang et al. proposed a LiDAR odometry method based on feature points. Li et al. proposed a tightly coupled LiDAR-inertial method. Wang et al. used intensity for place recognition. Chen et al. proposed a degeneracy detection method.~~① ~~These methods have achieved good results, but they still have some limitations.~~②

**修改后**

> ==**Geometry-only LiDAR-inertial odometry.** Tightly coupled filters and smoothers 【引用】 fuse scan matching with IMU preintegration and reach centimetre-level accuracy in structured outdoor scenes.==① ==They share one assumption: the surrounding geometry constrains all six degrees of freedom. In tunnels this assumption fails along the axis.==②
>
> ==**Degeneracy-aware estimation.** The closest work to ours 【引用】 detects degenerate directions from the eigenvalues of the matching Hessian and stops updating them.==③ This prevents wrong corrections, but the degenerate direction is then left to the IMU. We use the same detection step and add a measurement in exactly those directions.
>
> **Intensity in LiDAR SLAM.** Reflectance intensity has been used for place recognition and loop closure 【引用】, where it is compared between scans taken far apart in time. ==We use it inside odometry instead, between consecutive scans, where the intensity of a surface changes little.==④

改了什么（标号 | 原稿 | 改成；原稿留空表示原稿没有）：

```notes
1 | 逐篇罗列 | 按做法分类，每类先概括思路
2 | 仍有一些局限 | 每类末尾写出在什么条件下差在哪
3 |  | 点名最接近的工作，先肯定再讲代价
4 |  | 说清本文和这一类的不同
```

## 待办

- 用真实稿件测试。
