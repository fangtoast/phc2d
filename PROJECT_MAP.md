<!--
  Current state and evidence gates for the unified phc2d workspace.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# PROJECT MAP

| Metadata | Value |
|---|---|
| Status | Draft current state snapshot pending human review |
| Audience | 导师、研究生与项目负责人 |
| Owner | 研究生维护，导师审阅科学主张 |
| Last reviewed | 2026-12-01 |
| Reading time | 6 minutes |

本页只回答当前研究主线、已确认边界和下一道人工 gate。配置、日志、checkpoint、哈希与求解器输出留在 `runs/` 和数据 manifest；旧执行快照移至[项目地图历史快照](docs/reports/项目地图历史快照_20261126.md)，不再堆叠到当前入口。

[项目入口](README.md) · [文档首页](docs/index.md) · [当前结果](docs/结果/README.md) · [实验与证据库](docs/results/README.md) · [实验登记](experiments/registry.yaml)

## 当前研究主线

**正向代理的下一版以局部支路适配和加密带边监督为优先。** v51 小试中，只更新局部支路及联合更新读出都改善了目标域裕量，原 K5 整谱误差仍超过回退门。v51 的 B4 定向精化验证样本中，真实 81 点谱判为覆盖的 36 个有 8 个在同分辨率加密后翻转。下一步保留原权重作对照，先验 K5 训练回放能否保住原域，以及新监督能否识别粗网格误报；方向用途单独做 MPB 检查。[正向模型规划](docs/forward/planning/面向逆向设计的正向代理.md) · [受限更新试验](docs/results/forward/EXP-FWD-039-局部与读出微调.md) · [v51 标签口径](docs/results/forward/EXP-FWD-037-v51频谱与带边口径.md)

| 逆向工作的组成 | 要回答的问题 | 当前判断与下一步 |
|---|---|---|
| 数据生成与主动学习 | 哪些晶胞值得花一次 MPB 预算？新标签能改善预测，还是能补到稀缺目标？ | 正方晶格已有按目标选样和随机回灌对照，收益随目标变化。下一轮在独立候选池、等预算下验证。六方晶格与蜂窝结构先分别定义原胞、波矢和参考算例。[主动学习规划](docs/data/planning/README.md#active-learning) · [晶格扩展](docs/data/planning/README.md#lattice-scope) |
| 生成式硬件设计 | 给定带对和工作频率，能否稳定生成不同且满足要求的材料布局？ | v51 固定噪声试验中，周期 U-Net 在 B3 两方向的频率条件收益跨三种子可重复，B7 新批次两方向三个种子中有两个保守区间下界为正、四个跨零，WSL 已独立复核四例密集带边；B4 目标邻域重加权未通过改进 gate 且存在 B3、B7 回退风险；周期接缝 DiT 消融未显示可重复收益。17 个主请求的 U-Net 回放存在较多未判定；检索及局部变形对照已完成，后者在多数请求和种子组的确认下界高于 U-Net 上界。[U-Net 诊断](docs/results/inverse/EXP-INV-027-U-Net首轮诊断.md) · [B7 复验](docs/results/inverse/EXP-INV-028-B7频率控制复验.md) · [B4 重加权](docs/results/inverse/EXP-INV-029-B4条件分配对照.md) · [接缝消融](docs/results/inverse/EXP-INV-027-周期接缝消融.md) · [扩域评价](docs/results/inverse/EXP-INV-027-U-Net主请求扩域.md) · [生成设计规划](docs/inverse/planning/README.md#generative-design) |

两项工作以带版本的开发数据和冻结划分交接。M9 计算物理标签；N40 或 N56 按实验环境训练模型并导出候选，再交 M9 复核。主动查询批次回答选样效率，生成器整批输出回答设计命中率。同一晶胞可进入后续开发，评估保留独立样本。[跨机交接与验收](docs/指南/超算物理任务.md#data-handoff)

## 当前重点证据

| 范围 | 当前事实与证据边界 | 入口 |
|---|---|---|
| 九带对数据 | v51 候选库含 10,102 个不同晶胞，均衡实体 9,000；B7/B9 不同频率的开发与冻结覆盖仍不均衡，其他频率和生成器命中率待验证 | [EXP-DAT-195 审计](docs/results/data-provenance/EXP-DAT-195-均衡集v51审计.md) |
| 数据回灌与扩充 | B4 / 0.57 单带对前瞻对照未显示主动回灌相对随机回灌的稳定优势；扩充开发数据的原始生成物理命中仍低 | [EXP-DAT-199](docs/results/data-provenance/EXP-DAT-199-B4回灌前瞻对照.md) · [EXP-INV-026](docs/results/inverse/EXP-INV-026-扩充开发数据对照.md) |
| 可微代理逆向 | 来源 8、三来源与五个独立来源试验已完成各自数值和物理复核；局部带边误差可降低，但各路线均未取得目标覆盖 | [EXP-INV-012](docs/results/inverse/EXP-INV-012-来源8梯度与物理复核.md) · [EXP-INV-016](docs/results/inverse/EXP-INV-016-独立来源与物理反馈结果.md) |
| 生成式物理闭环 | EXP-INV-019 的 DDPM 与随机粗筛均未覆盖目标；EXP-INV-020 的最佳结构在 r192 有限 BZ 与局部细化中覆盖 0.57，但原 r64/96/128 分辨率门未通过 | [EXP-INV-019](docs/results/inverse/EXP-INV-019-扩散生成物理闭环.md) · [EXP-INV-020](docs/results/inverse/EXP-INV-020-条件扩散与物理复核.md) |
| B4–B5 / 0.54 单请求 | 原随机后验在三个 64 候选批次均交付确认解，合计 24/192。3 与 7 母系的两档抽样份额对照均未显示 5 个百分点改善。保留原采样和零母系增量基线 | [三模型对照](docs/results/inverse/EXP-INV-027-B4单请求三模型对照.md) · [重建诊断](docs/results/inverse/EXP-INV-031-B4带隙重建诊断.md) · [纯噪声采样](docs/results/inverse/EXP-INV-032-B4纯噪声采样与母系增量.md) · [母系数量与份额](docs/results/inverse/EXP-INV-033-B4母系数量与抽样份额.md) |
| 九个相邻 TE 带对 | 三种子固定 64 候选，九个仅开隙任务均交付，18 个指定频率任务中 13 个三种子均交付。B8–B9 / 0.80 三批无确认解 | [EXP-INV-034 结果](docs/results/inverse/EXP-INV-034-九带对交付测试.md) · [九带对总表](docs/reports/前十条TE能带逆向设计测试报告.md) |
| B8–B9 / 0.80 局部重建 | 固定掩膜复核分辨率后，低、中噪声两次重建均覆盖目标的母系分别为 4/4 和 3/4，达到预定门槛 | [EXP-INV-035 结果](docs/results/inverse/EXP-INV-035-B8开隙重建诊断.md) |
| B8–B9 / 0.80 纯噪声轨迹 | 固定批次的密集复核在 t=224 确认一例开隙且目标落在隙外。三组 t=19 掩膜均与终点一致，重复转变门槛未通过 | [EXP-INV-036 结果](docs/results/inverse/EXP-INV-036-B8纯噪声采样轨迹.md) |
| 十二域正向 | 63 个冻结 seed0 checkpoint 的 756/756 个十二域 cell 已完成；K8/K10/K15 未进入训练、validation、normalizer 或选模，结果仍限 surrogate | [EXP-FWD-023 完整结果](docs/results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |
| 单域与分支消融 | 72 个新增 checkpoint 的 432 个测试 cell 完成；普通 Full 的原域均值优于普通单支，但容量对照不保持该顺序 | [EXP-FWD-032](docs/results/forward/EXP-FWD-032-单域分支消融.md) |
| 等量混合分支 | EXP-FWD-033 的训练与 validation 证据已建立，测试及联合审计尚未全部完成，不提前形成新排序结论 | [实验协议](experiments/research/EXP-FWD-033-等量混合分支消融.md) |
| 新几何数据 | EXP-DAT-007/008 共 36,000 结构已生成并交付；正式 WSL 跨环境验收和新分布分辨率收敛仍须各自证据 | [耗时与来源](docs/results/data-provenance/MPB形状数据计算耗时汇总.md) |
| Field / adapted PINO | 校准、residual–frequency 与 inverse 准入仍未通过，不进入候选排序 | [历史准入](docs/results/field-physics/field_eigen_te_b4_dense_k_admission_20260722.md) |

## 保留的研究边界

- 全胞既有分布的 r64 结论不能自动转移到新结构分布；新数据需要自己的质量与分辨率门。
- 历史 50k、K5/K20/F50、十二域和分支消融结果只适用于各自冻结数据与训练合同，final-fit 或训练重叠 monitor 不代替 held-out test。
- 组件删除存在容量混杂；负 gate 不通过时不得读取 test 追调或自动扩大远端任务。
- 粗网格可能高估带隙；整体 MRE 较低也不保证最大带隙的 band/k 选择正确。[标签门](docs/results/field-physics/EXP-PHY-007-validation带隙标签门.md) · [真实响应差异](docs/results/field-physics/代理选频与真实响应差异_20260825.md)
- V2 Objective-Bridge 仅有其 seed0 replay 范围；full-cell 与新生成式路线不能继承该完成状态。

## 当前人工决策与下一 gate

1. **下一轮主动学习**先确定优先目标和物理求解预算，冻结同一候选池上的主动组、随机组与加密复核规则。按新增独立晶胞、目标覆盖和实际求解成本决定是否扩大选样。[数据规划](docs/data/planning/README.md#active-learning)
2. **下一轮生成设计**固定条件、模型输入和噪声编号，分别报告全部原始输出与筛选后子集的 MPB 确认结果。用匹配对照判断改进来自补入的数据还是生成方法。[逆向规划](docs/inverse/planning/README.md#generative-design)
3. **正向补充与物理准入**按原协议收尾。EXP-FWD-033 补齐测试与来源审计后再更新模型比较。EXP-DAT-007/008 仍需 WSL 复核及新分布的分辨率评估；正向代理用于候选排序前检查带序、波矢及带隙选择的一致性，Field/PINO 沿用原准入条件。[正向规划](docs/forward/planning/README.md) · [物理验证规划](docs/physics/planning/README.md)
4. **人工审阅**覆盖上述 Draft 结果的展示范围、公共 API 与数据保留规则。远端作业与仓库发布按各自授权执行。[维护计划](docs/engineering/planning/仓库治理与维护.md)

## 工程与维护入口

主干训练、冻结权重评估、反馈提案、逐轮回放和候选审计各有源码入口。EXP-FWD-007 的三个历史权重已核对固定输入的 CPU 输出。EXP-FWD-026 的 K5-Graded seed 0 仍待取回指定 SHA 的权重。详见[归属清单与验收](docs/engineering/planning/架构调整与迁移计划.md)。

- [系统架构](docs/参考/系统架构.md) · [核心代码导航](docs/参考/核心代码导航.md) · [公共 API 与兼容性](docs/参考/公共API与兼容性.md)
- [数据目录](data/README.md) · [实验与配置](experiments/README.md) · [工程约定](docs/conventions.md)
- [跨任务方法知识库](docs/方法/README.md#method-map) · [论文取舍与迁移](docs/参考/参考文献.md#paper-intake) · [文档与源码如何同步](docs/collaboration.md#docs-source)
- [仓库治理与维护](docs/engineering/planning/仓库治理与维护.md) · [维护与发布](docs/指南/维护与发布.md)

## 历史与详细内容

从[领域结论与证据索引](docs/results/README.md)查找实验，逆向批次可在[逆向结论](docs/inverse/results.md)页底按编号追溯。被取代计划、旧综合报告和执行快照由[历史档案](docs/历史档案.md)路由；历史内容不覆盖当前代码、配置和实际运行证据。
