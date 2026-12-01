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
| Last reviewed | 2026-11-26 |
| Reading time | 6 minutes |

本页只回答当前研究主线、已确认边界和下一道人工 gate。配置、日志、checkpoint、哈希与求解器输出留在 `runs/` 和数据 manifest；旧执行快照移至[项目地图历史快照](docs/reports/项目地图历史快照_20261126.md)，不再堆叠到当前入口。

[项目入口](README.md) · [文档首页](docs/index.md) · [当前结果](docs/结果/README.md) · [实验与证据库](docs/results/README.md) · [实验登记](experiments/registry.yaml)

## 当前研究主线

正向研究从晶胞预测能带，重点检验 K 截断、Binary/Graded 路线和结构分布变化下的可靠性。逆向有两条独立路线：

- **生成式逆向 INV-GEN-001**：从目标带对和频率生成多个晶胞，以主动选样补充稀缺实例，再用 MPB 检查最终结构。[研究方案](docs/inverse/planning/生成式逆向/逆向设计研究方案.md)
- **可微代理与物理反馈**：从初始晶胞出发，利用预测梯度和少量 MPB 观测调整结构，检验目标覆盖与制造扰动下的共同带隙。[研究方案](docs/inverse/planning/鲁棒带隙逆向/研究总方案.md)

低 surrogate 误差、候选排序、真实 solver replay 和物理设计成功是不同结论。早期 V2、Objective-Bridge、Field/PINO 与 full-cell 结果保留各自实验身份，不由新主线追溯升级。

## 当前重点证据

| 范围 | 当前事实与证据边界 | 入口 |
|---|---|---|
| 九带对数据 | v51 候选库含 10,102 个不同晶胞，均衡实体 9,000；B7/B9 不同频率的开发与冻结覆盖仍不均衡，其他频率和生成器命中率待验证 | [EXP-DAT-195 审计](docs/results/data-provenance/EXP-DAT-195-均衡集v51审计.md) |
| 数据回灌与扩充 | B4 / 0.57 单带对前瞻对照未显示主动回灌相对随机回灌的稳定优势；扩充开发数据的原始生成物理命中仍低 | [EXP-DAT-199](docs/results/data-provenance/EXP-DAT-199-B4回灌前瞻对照.md) · [EXP-INV-026](docs/results/inverse/EXP-INV-026-扩充开发数据对照.md) |
| 可微代理逆向 | 来源 8、三来源与五个独立来源试验已完成各自数值和物理复核；局部带边误差可降低，但各路线均未取得目标覆盖 | [EXP-INV-012](docs/results/inverse/EXP-INV-012-来源8梯度与物理复核.md) · [EXP-INV-016](docs/results/inverse/EXP-INV-016-独立来源与物理反馈结果.md) |
| 生成式物理闭环 | EXP-INV-019 的 DDPM 与随机粗筛均未覆盖目标；EXP-INV-020 的最佳结构在 r192 有限 BZ 与局部细化中覆盖 0.57，但原 r64/96/128 分辨率门未通过 | [EXP-INV-019](docs/results/inverse/EXP-INV-019-扩散生成物理闭环.md) · [EXP-INV-020](docs/results/inverse/EXP-INV-020-条件扩散与物理复核.md) |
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

1. **审阅当前 Draft 结果**：重点接受或要求修正 EXP-DAT-195/199、EXP-INV-016/020、EXP-FWD-023/032 的结论与展示范围。
2. **完成 EXP-FWD-033 证据链**：测试、来源哈希和联合审计完成后才更新模型比较；不自动提交新远端作业。
3. **保持新数据验收门**：完成 EXP-DAT-007/008 的 WSL 复核及必要的分辨率评估，再决定其是否支持新的正式训练主张。
4. **把 gap-selection 纳入 forward→inverse gate**：先检查完整 test split 的 band/k/gap 一致性，再决定是否扩大 real-MPB/Meep replay。
5. **Field/PINO 保持 blocked**：任一 frequency、dense-k、跨分辨率或 residual–error 门未过，不进入逆向排序。
6. **完成仓库治理审阅**：接受首批公共 API、数据保留规则和 Draft 维护文档后，再授权治理分支 push 与面向 `main` 的 PR。

## 工程与维护入口

当前源码基线为 `ba63fd9a`，主干训练、评估和物理回放已有独立入口。冻结权重评估、反馈提案、逐轮回放和候选审计分别有源码入口。EXP-FWD-007 的三个历史权重已核对固定输入的 CPU 输出。EXP-FWD-026 的 K5-Graded seed 0 仍待取回指定 SHA 的权重。详见[归属清单与验收](docs/engineering/planning/架构调整与迁移计划.md)。

- [系统架构](docs/参考/系统架构.md) · [核心代码导航](docs/参考/核心代码导航.md) · [公共 API 与兼容性](docs/参考/公共API与兼容性.md)
- [数据目录](data/README.md) · [实验与配置](experiments/README.md) · [工程约定](docs/conventions.md)
- [仓库治理与维护](docs/engineering/planning/仓库治理与维护.md) · [维护与发布](docs/指南/维护与发布.md)

## 历史与详细内容

从[领域结论与证据索引](docs/results/README.md)查找实验，逆向批次可在[逆向结论](docs/inverse/results.md)页底按编号追溯。被取代计划、旧综合报告和执行快照由[历史档案](docs/历史档案.md)路由；历史内容不覆盖当前代码、配置和实际运行证据。
