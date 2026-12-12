# 内容许可

本仓库的代码（`tools/`、`prototype/src/` 里的脚本与样式等）以 MIT 许可发布，见 `LICENSE`。

除下列例外，本仓库的其余内容（提示词、页面文字、标注数据、统计、说明文档等）以
[知识共享 署名 4.0 国际许可协议（CC BY 4.0）](https://creativecommons.org/licenses/by/4.0/deed.zh-hans) 发布。
转载或改编时请注明出处“落笔 论文提示词手册”并附上仓库链接。

## 论文图样

站内 40 张图样来自 26 篇论文，按原论文的 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans) 许可使用，图片版权归原权利人。复用时请保留作者、论文、原文链接和许可说明，并标明裁切、格式转换或其他改动。图片详情中的色值和写法提示由落笔整理。

- 首批 16 张图样从论文页面裁切并保存为 WebP，逐图元数据见 [figures.json](content/figures/figures.json)。
- 首批 9 张材料与能源图样来自期刊提供的整幅图片，按原尺寸转为 WebP，未裁切。第二批 15 张直接取自 PMC 开放存档，保留 JPEG 文件原样。逐图编号和处理说明见 [energy.json](content/figures/energy.json)。
- 上述说明适用于 `content/figures/img/`、`prototype/img/`、离线复制脚本 `prototype/assets/offline-images.js` 内的图片及网站截图中的相应图样。页面复制或下载为 PNG 时，会在图片周围添加白边。

| 原作者与论文 | 收录图号 | 处理 |
|---|---|---|
| Yasin Almalıoğlu 等，[Deep learning-based robust positioning for all-weather autonomous driving](https://doi.org/10.1038/s42256-022-00520-5) | 图 1、扩展数据图 2 | 裁切 |
| Huajie Wu 等，[Moving event detection from LiDAR point streams](https://doi.org/10.1038/s41467-023-44554-8) | 图 3、图 6 | 裁切 |
| Elia Kaufmann 等，[Champion-level drone racing using deep reinforcement learning](https://doi.org/10.1038/s41586-023-06419-4) | 图 2、图 3、扩展数据图 2 | 裁切 |
| Nicholas Zolman 等，[SINDy-RL for interpretable and efficient model-based reinforcement learning](https://doi.org/10.1038/s41467-025-65738-4) | 图 1、图 2 | 裁切 |
| Danijar Hafner 等，[Mastering diverse control tasks through world models](https://doi.org/10.1038/s41586-025-08744-2) | 图 1、图 4、图 5 | 裁切 |
| Milad Shafiee 等，[Viability leads to the emergence of gait transitions in learning agile quadrupedal locomotion on challenging terrains](https://doi.org/10.1038/s41467-024-47443-w) | 图 7、图 2、图 3 | 裁切 |
| Ilija Radosavovic 等，[Real-world humanoid locomotion with reinforcement learning](https://doi.org/10.1126/scirobotics.adi9579) | 图 8 | 裁切 |
| Zheng Tang 等，[Revealing the closed pore formation of waste wood-derived hard carbon for advanced sodium-ion battery](https://doi.org/10.1038/s41467-023-39637-5) | 图 5、图 6、图 7 | 整图转 WebP |
| Simon Batzner 等，[E(3)-equivariant graph neural networks for data-efficient and accurate interatomic potentials](https://doi.org/10.1038/s41467-022-29939-5) | 图 1、图 2、图 5 | 整图转 WebP |
| Amil Merchant 等，[Scaling deep learning for materials discovery](https://doi.org/10.1038/s41586-023-06735-9) | 图 2、图 1 | 整图转 WebP |
| Zuyun He 等，[Activating lattice oxygen in NiFe-based (oxy)hydroxide for water electrolysis](https://doi.org/10.1038/s41467-022-29875-4) | 图 1 | 整图转 WebP |
| Tingting Song 等，[Strong and ductile titanium–oxygen–iron alloys by additive manufacturing](https://doi.org/10.1038/s41586-023-05952-6) | [图 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC10232360.1/41586_2023_5952_Fig2_HTML.jpg) | 原始 JPEG |
| Ruixin Zhu 等，[Tough double network hydrogels with rapid self-reinforcement and low hysteresis based on highly entangled networks](https://doi.org/10.1038/s41467-024-45485-8) | [图 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC10864390.1/41467_2024_45485_Fig5_HTML.jpg) | 原始 JPEG |
| Claudio Zeni 等，[A generative model for inorganic materials design](https://doi.org/10.1038/s41586-025-08628-5) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11922738.1/41586_2025_8628_Fig1_HTML.jpg) | 原始 JPEG |
| Arslan Mazitov 等，[PET-MAD as a lightweight universal interatomic potential for advanced materials modeling](https://doi.org/10.1038/s41467-025-65662-7) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC12660877.1/41467_2025_65662_Fig1_HTML.jpg) | 原始 JPEG |
| Siheng Wang 等，[Strong, tough, ionic conductive, and freezing-tolerant all-natural hydrogel enabled by cellulose-bentonite coordination interactions](https://doi.org/10.1038/s41467-022-30224-8) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC9213515.1/41467_2022_30224_Fig4_HTML.jpg) | 原始 JPEG |
| Suting Weng 等，[Temperature-dependent interphase formation and Li+ transport in lithium metal batteries](https://doi.org/10.1038/s41467-023-40221-0) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10368715.1/41467_2023_40221_Fig1_HTML.jpg) | 原始 JPEG |
| Chang Li 等，[Enabling selective zinc-ion intercalation by a eutectic electrolyte for practical anodeless zinc batteries](https://doi.org/10.1038/s41467-023-38460-2) | [图 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC10224959.1/41467_2023_38460_Fig3_HTML.jpg) | 原始 JPEG |
| Wenhua Zuo 等，[Engineering Na+-layer spacings to stabilize Mn-based layered cathodes for sodium-ion batteries](https://doi.org/10.1038/s41467-021-25074-9) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8360981.1/41467_2021_25074_Fig1_HTML.jpg) | 原始 JPEG |
| Han Wu 等，[Alkaline-based aqueous sodium-ion batteries for large-scale energy storage](https://doi.org/10.1038/s41467-024-44855-6) | [图 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC10794691.1/41467_2024_44855_Fig5_HTML.jpg) | 原始 JPEG |
| Ju-Sik Kim 等，[Surface engineering of inorganic solid-state electrolytes via interlayers strategy for developing long-cycling quasi-all-solid-state lithium batteries](https://doi.org/10.1038/s41467-023-36401-7) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC9922298.1/41467_2023_36401_Fig1_HTML.jpg) | 原始 JPEG |
| Jiehao Fu 等，[19.31% binary organic solar cell and low non-radiative recombination enabled by non-monotonic intermediate state transition](https://doi.org/10.1038/s41467-023-37526-5) | [图 5](https://pmc-oa-opendata.s3.amazonaws.com/PMC10063688.1/41467_2023_37526_Fig5_HTML.jpg) | 原始 JPEG |
| Qi Hu 等，[Subnanometric Ru clusters with upshifted D band center improve performance for alkaline hydrogen evolution reaction](https://doi.org/10.1038/s41467-022-31660-2) | [图 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC9270335.1/41467_2022_31660_Fig3_HTML.jpg) | 原始 JPEG |
| Zheng Liang 等，[Homogenizing out-of-plane cation composition in perovskite solar cells](https://doi.org/10.1038/s41586-023-06784-0) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC10733143.1/41586_2023_6784_Fig4_HTML.jpg) | 原始 JPEG |
| Xing Chen 等，[Revealing the role of interfacial water and key intermediates at ruthenium surfaces in the alkaline hydrogen evolution reaction](https://doi.org/10.1038/s41467-023-41030-1) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10468501.1/41467_2023_41030_Fig1_HTML.jpg) | 原始 JPEG |
| Femke J. M. M. Nijsse 等，[The momentum of the solar energy transition](https://doi.org/10.1038/s41467-023-41971-7) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10582067.1/41467_2023_41971_Fig1_HTML.jpg) | 原始 JPEG |

## 字体与语料

- `prototype/fonts/` 中的 Luobi Song 是思源宋体（Source Han Serif）的裁剪版，按 SIL Open Font License 1.1 发布，详见[字体许可](prototype/fonts/OFL.txt)。
- 写作卡片中的中文示例由落笔编写，论文结构标注和评审意见均为整理与概括。论文原文、评审文件及提取的原文文字仅用于本地分析，仓库提供出版方和评审文件的链接。
