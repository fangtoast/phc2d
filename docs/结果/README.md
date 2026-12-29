---
title: 当前结果
summary: 当前主要实验的结论、状态、Experiment ID 与证据入口。
page_type: landing
status: draft
audience: 研究使用者、导师与结果审阅者
owner: 研究生维护，导师审阅研究主张
last_reviewed: 2026-12-12
reading_time: 5 minutes
primary_layer: L3
---

<!--
  Human-readable current result overview for phc2d.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 当前结果

项目要解决的是同一个设计模型能否随要求变化，持续交付经得起复核的结构。把目标交给生成器后，至少有三种不同的“成功”。**找到一个合格结构、提高整批命中率、证明模型响应了指定条件**，各自需要不同的证据。

## 现在最值得追问的三个问题 { #research-questions }

| 要判断什么 | 已经观察到什么 | 还需要什么 |
|---|---|---|
| 在固定次数内能交付吗？ | [九带对测试](../results/inverse/EXP-INV-034-九带对交付测试.md)中，18 个指定频率任务有 13 个在三个训练种子下都交付了至少一个确认解。每批有 64 个原始候选。 | 逐个目标检查未判定比例和多批次稳定性。13/18 的分母是目标数。 |
| 模型真的会跟随频率变化吗？ | 在 B8–B9 上，[配对复验](../results/inverse/EXP-INV-074-B8未判定统一复核.md)显示部分调频收益区间仍允许负值。 | 固定起始噪声，只改频率，再交叉评价。两个方向都要检查。 |
| 知道应该改动哪一块材料吗？ | [历史几何编辑对](../results/inverse/EXP-INV-081-历史几何编辑对恢复.md)可以比较修改前后的上下带边。 | 在没参与开发的母晶胞上，检验同一起点的多个可选改法。此前的配对记录不能代替这项比较。 |

## 各领域的结论与下一步 { #domain-results }

按领域继续阅读，[正向预测](../forward/results.md) · [逆向设计](../inverse/results.md) · [数据建设](../data/results.md) · [物理验证](../physics/results.md) · [工程维护](../engineering/results.md)。

查某个实验时，先从领域结论页确认比较对象和适用范围，再沿实验编号核对证据。按[证据等级](../概念/研究主线与证据等级.md)区分代理评估、求解器回放与物理验证。准备复现时，先读[分级复现](../指南/分级复现.md)，再查[实验协议与决策](../planning/README.md)。

<!-- result-overview:start -->

| 领域 | 结论与条件 | 比较或验收门 | 决定与证据 |
|---|---|---|---|
| [正向](../forward/results.md) | 同样 256 个 v51 开发样本、80 步，只更新局部分支或再加读出，目标域裕量 MAE 从 0.01220 降至 0.00971 或 0.00802 | 同时 K5 全谱 MRE 从 0.563% 升至 0.850% 或 0.927%；v51 验证仅一个覆盖正例 | 优先验证原域回放与独立加密带边监督 [受限更新对照](../results/forward/EXP-FWD-039-局部与读出微调.md) · [v51 波矢口径](../results/forward/EXP-FWD-037-v51频谱与带边口径.md) |
| [逆向](../inverse/results.md) | v51 的 U-Net 在 B3–B4 两个目标上显示跨三种子频率响应；B7 新批次的 2/6 个区间下界为正 | 同噪声的匹配输入相对交叉频率输入在 B3 的逐种子保守区间下界均为正 | 保留未判定范围并对照检索和变形；WSL 已独立复核四例密集带边 [B7 新批次](../results/inverse/EXP-INV-028-B7频率控制复验.md) · [首轮证据](../results/inverse/EXP-INV-027-U-Net首轮诊断.md) |
| [数据](../data/results.md) | v51 候选库有 10,102 个不同晶胞，均衡集有 9,000 个 | 九个主带对达到数量配额，带对内频率覆盖仍有差异 | 继续核查各频段 [证据](../results/data-provenance/EXP-DAT-195-均衡集v51审计.md) |
| [物理](../physics/results.md) | EXP-PHY-007 的 64 个验证结构中，18 个同时满足带边与分辨率稳定条件 | 标签验收门失败 | 暂停依赖该标签的损失训练。[结果](../results/field-physics/EXP-PHY-007-validation带隙标签门.md) |
| [工程](../engineering/results.md) | EXP-FWD-007 三个历史模型的固定 CPU 输出逐字节一致 | EXP-FWD-026 的 K5-Graded seed 0 缺少指定 SHA 权重 | 取回权重后核验 [证据](../engineering/planning/架构调整与迁移计划.md) |

<!-- result-overview:end -->

上表取各领域人工维护的第一条结论。需要查前后的对照条件时，从领域页进入具体实验。下一轮要比较什么，见[研究规划](../planning/README.md)。准备组会时可以从[专题报告与图集](../reports/README.md)了解整段研究的背景。

## 查阅历史记录 { #historical-records }

下方总表保留整理时的状态，部分判断已有后续复核。[实验与证据库](../results/README.md) · [结果写作规范](实验结果规范.md)

<details markdown="1"><summary>展开历史结果总表</summary>

## 主要实验

| Experiment ID | 证据层级 | 状态 | 当前结论 | 阅读入口 |
|---|---|---|---|---|
| `EXP-INV-019` | single-seed solver replay | measurements complete, Draft | DDPM 与随机各20个候选的81点 MPB 目标覆盖均为0；各两例加密均未命中 | [结果页](../results/inverse/EXP-INV-019-扩散生成物理闭环.md) |
| `EXP-FWD-032` | surrogate held-out / cross-domain / external transfer | 432 个新增测试 cell 完成，Draft review | 四个原域的普通 Full 三 seed 平均 MRE 均低于普通单支；容量对照不保持该顺序，3 个训练 seed 未通过停止门 | [Draft 结果页](../results/forward/EXP-FWD-032-单域分支消融.md) |
| `EXP-FWD-024` | surrogate training overlap / native held-out / external geometry transfer | 54 项训练和原生测试、162 个新评估单元完成；Draft review | F50 Binary ConvNeXt 在 DAT-007 12k / DAT-008 24k 的三 seed Bands 1–10 MRE 为 0.217% / 0.354%；13/54 训练过收敛门，新几何分辨率与正式 WSL MPB 复算待验证 | [Draft 结果页](../results/forward/EXP-FWD-024-训练集与新几何迁移测试.md) |
| `EXP-DAT-007/008` | real-MPB generation runtime | generated and delivered, acceptance pending | 36000结构、18族、失败0；旧/新批次求解工期11分53秒/21分02秒，WSL正式复算待完成 | [耗时汇总](../results/data-provenance/MPB形状数据计算耗时汇总.md) |
| `EXP-PHY-001` | physical validation | completed | r64 满足当前 B/G 分布的预注册误差门并完成 WSL 交叉验收 | [短结果](EXP-PHY-001-MPB分辨率.md) · [详细证据](../results/data-provenance/全胞MPB分辨率收敛验证_20260817.md) |
| `EXP-FWD-004` | surrogate held-out | completed | ConvNeXt 是 B/G native 三 seed 最优候选，但跨路线和分辨率迁移仍退化 | [短结果](EXP-FWD-004-全胞升级模型.md) · [详细证据](../results/forward/full_cell_forward_model_upgrade_50k_evaluation_20260810.md) |
| `EXP-FWD-005` | surrogate held-out | completed, seed 0 | K20 B/G 单路线与跨路线评估完成；本域明显优于跨路线 | [详细证据](../results/forward/full_cell_k20_b_g_seed0_cross_eval_20260820.md) |
| `EXP-FWD-006` | surrogate cross-domain | completed | 272 个四域评估单元完成；不支持单一模型族跨域普遍最优 | [详细证据](../results/forward/全胞K20与50K跨数据域正向验证_20260820.md) |
| `EXP-FWD-007` | surrogate cross-domain | completed, Draft review | K5 17-task 与 K5/K20/F50 六域 510-cell held-out 重推完成，旧 272-cell 回归通过；缺 paired-bootstrap/resource 汇总，尚不作 promotion | [Draft 结果页](../results/forward/EXP-FWD-007-K5训练与六域验证.md) |
| `EXP-FWD-009` | surrogate cross-domain | completed with convergence waiver, Draft review | 五个权重热启动身份收敛，最终 17 个 K5 身份完成六域 510-cell、408/272 回归和 102-cell bootstrap；仅 9/17 满足主收敛门 | [Draft 结果页](../results/forward/EXP-FWD-009-K5权重热启动与六域验证.md) |
| `EXP-FWD-010` | surrogate cross-domain | completed with convergence not met, Draft review | joint 各 4k 从零完成 seed0 固定 200 轮与六域 6-cell；Binary 末窗略未过门，六域均未击败最佳 K5 单路线 | [009/010 汇总](../results/forward/EXP-FWD-009-K5权重热启动与六域验证.md) |
| `EXP-FWD-011` | surrogate cross-domain | completed with convergence not met, Draft review | Binary/Graded 同时续训至总 epoch 300；Graded 与等权末窗未过门，六域相对 200 轮五升一降，只在 K5 Binary 击败最佳单路线 | [009/010/011 汇总](../results/forward/EXP-FWD-009-K5权重热启动与六域验证.md) |
| `EXP-FWD-012` | train/validation prior audit | completed negative gate, Draft review | X/M 一阶 Bragg 先验最大 gap-center 命中均为 0；停止 EXP-FWD-013，不启动训练 | [Draft 结果页](../results/forward/EXP-FWD-012-工作频率先验覆盖审计.md) |
| `EXP-FWD-019` | surrogate validation component attribution | confirmation completed, attribution partial, Draft review | 42项三种子确认完成；ConvNeXt大核稳定贡献信号最强，FNO/Joint仍有容量混杂，TFNO channel未通过Graded方向一致性门；23/42终态未收敛，六域评估与test未执行 | [Draft 结果页](../results/forward/EXP-FWD-019-组件归因三种子确认.md) |
| `EXP-FWD-020` | exploratory held-out surrogate | completed, G2 not passed, Draft review | 36 个冻结 checkpoint 的六域 216-cell 已完成；native MRE 0.297%，双重跨域为 5.409%，7x7 没有全局一致优势；无 promotion 或物理结论 | [Draft 结果页](../results/forward/EXP-FWD-020-全局局部带隙算子六域交叉评估.md) |
| `EXP-FWD-021/023` | seed0 exploratory surrogate | 756/756 cells complete, Draft | 七种制度 × 九模型 × 十二域；K8/K10/K15 未参与训练或选模，数据仍待 WSL 验收 | [完整表](../results/forward/EXP-FWD-023-七种训练制度十二域完整结果.md) |
| `EXP-FWD-022` | validation-only | capability complete, Draft | 冻结依赖不等于独立能力；30 项重训仅 11 项过末窗收敛门，无 test | [联合判读](../results/forward/EXP-FWD-022-分支依赖与独立能力.md) |
| `EXP-FWD-024/025` | implementation + partial training | active | 2026-10-21 核验终态记录分别为 44/54、9/30；不代表全训练完成或测试结论 | [当前 gate](https://github.com/fangtoast/phc2d/blob/main/PROJECT_MAP.md) |
| `EXP-DAT-007` | cluster generation | pending WSL acceptance | 六类孔形共 12,000 条、零失败；pilot 为用户豁免，尚无数值收敛或模型迁移结论 | [合同](https://github.com/fangtoast/phc2d/blob/main/experiments/research/EXP-DAT-007-%E5%8D%95%E5%AD%94%E5%BD%A2%E7%8A%B6%E8%BF%81%E7%A7%BB%E6%B5%8B%E8%AF%95.md) |
| `EXP-INV-004` | solver replay | completed, seed 0 | Objective-Bridge 完成 Test625 real-MPB replay，但尚无跨 seed 结论 | [短结果](EXP-INV-004-Objective-Bridge.md) · [详细证据](../results/inverse/a2_inverse_objective_bridge_seed0_v1_20260727.md) |
| `EXP-PHY-003` | admission gate | blocked | Field/adapted PINO 三项准入未通过，不进入当前正式 inverse 主线 | [详细证据](../results/field-physics/field_eigen_te_b4_dense_k_admission_20260722.md) |
| `EXP-PHY-004` | physical sensitivity | completed | K5 全量 MRE 较低，但代表样本最大带隙选择失配可显著改变真实 Meep 响应 | [详细证据](../results/field-physics/代理选频与真实响应差异_20260825.md) |

<a id="当前结论"></a>

## 编表时的结论

1. 当前证据支持推荐全胞 MPB `resolution=64`；新结构分布仍需自己的数据质量门。
2. 全胞正向模型在本域已有稳定候选，但 K 截断、路线与样本分布改变会造成明显域偏移。
3. V2 inverse 的 seed-0 replay 已完成；full-cell inverse 的正式训练、筛选和 replay 仍未完成。
4. Field/adapted PINO 仍是被阻塞的历史方向，不能与当前全胞正向结果并列宣传。
5. K5 的整体 held-out MRE 较低，但最大带隙的离散 band/k 选择可能失配；forward 进入 inverse 选频前需要独立的 gap-selection 与 real-solver sensitivity gate。
6. EXP-FWD-019在F50 validation上确认ConvNeXt大核、FNO primary spectral与Joint spectral的稳定删除敏感性；只有ConvNeXt当前接近低容量混杂证据，且整体组件归因仍受收敛和六域评估缺口限制。
7. EXP-FWD-020 的六域 held-out 结果显示强域偏移；7x7 局部核的收益依赖 source/target/lane，不能作为通用架构升级或 physical claim。

## 证据路径

| 想核查什么 | 入口 |
|---|---|
| 正式 Experiment ID、状态与跨层映射 | [`experiments/registry.yaml`](https://github.com/fangtoast/phc2d/blob/main/experiments/registry.yaml) |
| V2 数据上的正向、查询与 inverse | [V2 10k 证据集合](../results/V2-10k正式结果.md) |
| 全胞数据验收、正向与物理验证 | [全胞数据证据集合](../results/全胞数据正式结果.md) |
| 完整 evidence 页面与历史兼容入口 | [实验与证据库](../results/README.md) |
| 当前 full-cell inverse 协议 | [全胞逆向索引](../planning/全胞逆向索引.md) |

以上 ID 来自统一 Experiment Registry。历史制品不因建立短结果页而追溯改名；短结果负责结论和决策，详细证据页负责可复核边界，raw runs 不进入人类结果正文。

</details>
