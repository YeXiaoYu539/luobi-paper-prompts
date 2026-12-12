# 内容许可

本仓库的代码（`tools/`、`prototype/src/` 里的脚本与样式等）以 MIT 许可发布，见 `LICENSE`。

除下列例外，本仓库的其余内容（提示词、页面文字、标注数据、统计、说明文档等）以
[知识共享 署名 4.0 国际许可协议（CC BY 4.0）](https://creativecommons.org/licenses/by/4.0/deed.zh-hans) 发布。
转载或改编时请注明出处“落笔 论文提示词手册”并附上仓库链接。

## 论文图样

站内 70 张图样来自 56 篇论文，按原论文的 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans) 许可使用，图片版权归原权利人。复用时请保留作者、论文、原文链接和许可说明，并标明裁切、格式转换或其他改动。图片详情中的色值和写法提示由落笔整理。

- 首批 16 张图样从论文页面裁切并保存为 WebP，逐图元数据见 [figures.json](content/figures/figures.json)。
- 首批 9 张材料与能源图样来自期刊提供的整幅图片，按原尺寸转为 WebP，未裁切。第二批 15 张直接取自 PMC 开放存档，保留 JPEG 文件原样。逐图编号和处理说明见 [energy.json](content/figures/energy.json)。
- 人工智能、电子与通信、机械与制造、环境与气候、生物医学工程的 30 张 JPEG 保留 PMC 开放存档原文件。图号、出处、许可和来源 URL 见 [library.json](content/figures/library.json)。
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
| Bernardino Romera-Paredes 等，[Mathematical discoveries from program search with large language models](https://doi.org/10.1038/s41586-023-06924-6) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10794145.1/41586_2023_6924_Fig1_HTML.jpg) | 原始 JPEG |
| Alhussein Fawzi 等，[Discovering faster matrix multiplication algorithms with reinforcement learning](https://doi.org/10.1038/s41586-022-05172-4) | [图 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC9534758.1/41586_2022_5172_Fig2_HTML.jpg) | 原始 JPEG |
| Chuhan Wu 等，[Communication-efficient federated learning via knowledge distillation](https://doi.org/10.1038/s41467-022-29763-x) | [图 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC9018897.1/41467_2022_29763_Fig3_HTML.jpg) | 原始 JPEG |
| Fabrizio Gilardi 等，[ChatGPT outperforms crowd workers for text-annotation tasks](https://doi.org/10.1073/pnas.2305016120) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10372638.1/pnas.2305016120fig01.jpg) | 原始 JPEG |
| Logan G. Wright 等，[Deep physical neural networks trained with backpropagation](https://doi.org/10.1038/s41586-021-04223-6) | [图 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC8791835.1/41586_2021_4223_Fig3_HTML.jpg) | 原始 JPEG |
| Li Zheng 等，[Unifying the design space and optimizing linear and nonlinear truss metamaterials by generative modeling](https://doi.org/10.1038/s41467-023-42068-x) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10663604.1/41467_2023_42068_Fig1_HTML.jpg) | 原始 JPEG |
| H. Zhang 等，[An optical neural chip for implementing complex-valued neural network](https://doi.org/10.1038/s41467-020-20719-7) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC7815828.1/41467_2020_20719_Fig1_HTML.jpg) | 原始 JPEG |
| Yueyi Yuan 等，[Independent phase modulation for quadruplex polarization channels enabled by chirality-assisted geometric-phase metasurfaces](https://doi.org/10.1038/s41467-020-17773-6) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC7442839.1/41467_2020_17773_Fig1_HTML.jpg) | 原始 JPEG |
| Amritanand Sebastian 等，[Benchmarking monolayer MoS2 and WS2 field-effect transistors](https://doi.org/10.1038/s41467-020-20732-w) | [图 6](https://pmc-oa-opendata.s3.amazonaws.com/PMC7846590.1/41467_2020_20732_Fig6_HTML.jpg) | 原始 JPEG |
| Ziyi Zhu 等，[Compensation-free high-dimensional free-space optical communication using turbulence-resilient vector beams](https://doi.org/10.1038/s41467-021-21793-1) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC7955115.1/41467_2021_21793_Fig4_HTML.jpg) | 原始 JPEG |
| Junqiu Liu 等，[High-yield, wafer-scale fabrication of ultralow-loss, dispersion-engineered silicon nitride photonic circuits](https://doi.org/10.1038/s41467-021-21973-z) | [图 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8052462.1/41467_2021_21973_Fig2_HTML.jpg) | 原始 JPEG |
| Sajjad Abdollahramezani 等，[Electrically driven reprogrammable phase-change metasurface reaching 80% efficiency](https://doi.org/10.1038/s41467-022-29374-6) | [图 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC8967895.1/41467_2022_29374_Fig3_HTML.jpg) | 原始 JPEG |
| Damien Loterie 等，[High-resolution tomographic volumetric additive manufacturing](https://doi.org/10.1038/s41467-020-14630-4) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC7015946.1/41467_2020_14630_Fig1_HTML.jpg) | 原始 JPEG |
| Bo Peng 等，[Machine learning-enabled constrained multi-objective design of architected materials](https://doi.org/10.1038/s41467-023-42415-y) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10587057.1/41467_2023_42415_Fig1_HTML.jpg) | 原始 JPEG |
| Aiden A. Martin 等，[Dynamics of pore formation during laser powder bed fusion additive manufacturing](https://doi.org/10.1038/s41467-019-10009-2) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC6491446.1/41467_2019_10009_Fig4_HTML.jpg) | 原始 JPEG |
| Gaurav Gardi 等，[Microrobot collectives with reconfigurable morphologies, behaviors, and functions](https://doi.org/10.1038/s41467-022-29882-5) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC9043221.1/41467_2022_29882_Fig4_HTML.jpg) | 原始 JPEG |
| Yaoye Hong 等，[Boundary curvature guided programmable shape-morphing kirigami sheets](https://doi.org/10.1038/s41467-022-28187-x) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8792031.1/41467_2022_28187_Fig1_HTML.jpg) | 原始 JPEG |
| Haitao Yang 等，[Computational design of ultra-robust strain sensors for soft robot perception and autonomy](https://doi.org/10.1038/s41467-024-45786-y) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC10883982.1/41467_2024_45786_Fig1_HTML.jpg) | 原始 JPEG |
| Rong Tang 等，[Air quality and health co-benefits of China’s carbon dioxide emissions peaking before 2030](https://doi.org/10.1038/s41467-022-28672-3) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC8866434.1/41467_2022_28672_Fig1_HTML.jpg) | 原始 JPEG |
| Xing Yuan 等，[Anthropogenic shift towards higher risk of flash drought over China](https://doi.org/10.1038/s41467-019-12692-7) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC6789133.1/41467_2019_12692_Fig1_HTML.jpg) | 原始 JPEG |
| Josep G. Canadell 等，[Multi-decadal increase of forest burned area in Australia is linked to climate change](https://doi.org/10.1038/s41467-021-27225-4) | [图 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC8626427.1/41467_2021_27225_Fig2_HTML.jpg) | 原始 JPEG |
| Michelle R. McCrystall 等，[New climate models reveal faster and larger increases in Arctic precipitation than previously projected](https://doi.org/10.1038/s41467-021-27031-y) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC8633026.1/41467_2021_27031_Fig4_HTML.jpg) | 原始 JPEG |
| R. Iestyn Woolway 等，[Phenological shifts in lake stratification under climate change](https://doi.org/10.1038/s41467-021-22657-4) | [图 3](https://pmc-oa-opendata.s3.amazonaws.com/PMC8055693.1/41467_2021_22657_Fig3_HTML.jpg) | 原始 JPEG |
| Yuchen Zhang 等，[Skilful nowcasting of extreme precipitation with NowcastNet](https://doi.org/10.1038/s41586-023-06184-4) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC10356617.1/41586_2023_6184_Fig4_HTML.jpg) | 原始 JPEG |
| Yuzhe Yang 等，[The limits of fair medical imaging AI in real-world generalization](https://doi.org/10.1038/s41591-024-03113-4) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC11485237.1/41591_2024_3113_Fig1_HTML.jpg) | 原始 JPEG |
| Zhengwu Liu 等，[Neural signal analysis with memristor arrays towards high-efficiency brain–machine interfaces](https://doi.org/10.1038/s41467-020-18105-4) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC7447752.1/41467_2020_18105_Fig1_HTML.jpg) | 原始 JPEG |
| Francis R. Willett 等，[A high-performance speech neuroprosthesis](https://doi.org/10.1038/s41586-023-06377-x) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC10468393.1/41586_2023_6377_Fig4_HTML.jpg) | 原始 JPEG |
| Yidan Ding 等，[EEG-based brain-computer interface enables real-time robotic hand control at individual finger level](https://doi.org/10.1038/s41467-025-61064-x) | [图 2](https://pmc-oa-opendata.s3.amazonaws.com/PMC12209421.1/41467_2025_61064_Fig2_HTML.jpg) | 原始 JPEG |
| Byeongmoon Lee 等，[High-performance compliant thermoelectric generators with magnetically self-assembled soft heat conductors for self-powered wearable electronics](https://doi.org/10.1038/s41467-020-19756-z) | [图 4](https://pmc-oa-opendata.s3.amazonaws.com/PMC7684283.1/41467_2020_19756_Fig4_HTML.jpg) | 原始 JPEG |
| Jin Ge 等，[A bimodal soft electronic skin for tactile and touchless interaction in real time](https://doi.org/10.1038/s41467-019-12303-5) | [图 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC6764954.1/41467_2019_12303_Fig1_HTML.jpg) | 原始 JPEG |

## 字体与语料

- `prototype/fonts/` 中的 Luobi Song 是思源宋体（Source Han Serif）的裁剪版，按 SIL Open Font License 1.1 发布，详见[字体许可](prototype/fonts/OFL.txt)。
- 写作卡片中的中文示例由落笔编写，论文结构标注和评审意见均为整理与概括。论文原文、评审文件及提取的原文文字仅用于本地分析，仓库提供出版方和评审文件的链接。
