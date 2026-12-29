---
title: 实验与证据库
summary: 保存可追溯的结果证据、数据身份集合与历史兼容入口。
page_type: landing
status: draft
audience: 复现执行者、结果审阅者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-12
reading_time: 4 minutes
primary_layer: L3
---

<!--
  Evidence-store navigation for the synchronized phc2d workspace.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

<a id="results-home"></a>

# 实验与证据库

知道实验编号时，在站内搜索中输入完整编号，例如 `EXP-INV-022`。同一编号可能有校准、生成和追加复核。先认准标题里的任务，再检查结果页的输入与对照。

| 手里的线索 | 怎样定位 | 复查重点 |
|---|---|---|
| EXP-INV 或目标频率 | [逆向实验批次表](../inverse/results.md#inverse-evidence-index) | 同一目标下的种子、预算、原始输出与入选子集 |
| EXP-FWD 或模型名 | [正向实验](forward/README.md)与[连续查询](query/README.md) | 权重身份、数据域、带序与测试划分 |
| EXP-DAT 或数据版本 | [数据来源](data-provenance/README.md) | 实体数、谱记录数、去重、频率覆盖与划分 |
| EXP-PHY 或求解条件 | [物理计算](field-physics/README.md) | 材料、偏振、波矢和分辨率，周期或有限结构 |

### 用同一个实验编号找不同的证据 { #lookup-example }

若要核对 0.471 的结论，应打开 [EXP-INV-022 带边采样校准](inverse/EXP-INV-022-带边采样校准.md)，比较同一个结构的不同网格。如果问题是一个模型能否在九个带对找到解，应打开[单模型九带对验证](inverse/EXP-INV-022-单模型九带对验证.md)，核对候选预算和筛选范围。把开发晶胞的校准结果计入生成器交付会改变命中率的含义。

如果结果页显示“仓库路径”，请从持有原始数据的工作区按相对路径读取。公开站点提供可发布的源码和配置副本，完整权重与运行目录保留在研究环境中。

各领域的当前结论及其依据如下。[正向预测](../forward/results.md) · [逆向设计](../inverse/results.md) · [数据建设](../data/results.md) · [工程维护](../engineering/results.md) · [物理验证](../physics/results.md)。

按领域读当前结论，按下表查找特定数据集的早期评估。[当前结果](../结果/README.md)汇总各领域结论。

> **证据边界：** 完整 `run.log`、`metrics.json`、checkpoint 和原始图件位于 Git 之外的 `runs/`。报告存在不等于实验完成；surrogate、solver replay 与 physical validation 不可互相替代。

## 当前证据集合

<a id="field-physics-results"></a>
<a id="inverse-results"></a>

| 数据范围 | shape 与任务 | 入口 |
|---|---|---|
| V2 10k | `Wh[10000,31,10]`；A1 Forward/Query、inverse 与 real-MPB replay | [V2 10k 证据集合](V2-10k正式结果.md) |
| 新全胞数据 | `Wh[N,81,10]`；数据验收、10k/50k/K20 正向、跨域验证与 Meep | [全胞数据证据集合](全胞数据正式结果.md) |

### 日期化历史快照

下列页面只保留当时的局部运行记录，**不进入正式结果白名单**：

| 证据 | 入口 |
|---|---|
| Representation Benchmark | [2026-08-03](representation_benchmark_20260803.md) · [2026-08-13](representation_benchmark_20260813.md) · [2026-08-17](representation_benchmark_20260817.md) · [2026-08-19](representation_benchmark_20260819.md) · [2026-08-20](representation_benchmark_20260820.md) · [2026-08-21](representation_benchmark_20260821.md) · [2026-08-25](representation_benchmark_20260825.md) |

## 证据使用规则

1. 先确认 `dataset_scope`、target shape、seed 和模型身份，再比较指标。
2. 明确区分 `surrogate_held_out`、`solver_replay` 与 `physical_validation`。
3. 结果页必须能够回链到 run、配置、manifest、metrics 或 solver 产物。
4. 环境检查、导入记录、preflight、smoke、dry-run 和普通训练流水账只作为原始或历史证据。

## 冻结与兼容入口

| 内容 | 入口 | 处理方式 |
|---|---|---|
| Forward 旧分类 | [Forward 索引](forward/README.md) | 保留旧链接；当前结论由上级结果总览路由 |
| Inverse 旧分类 | [Inverse 索引](inverse/README.md) | 保留 replay 与 preflight 的层级差异 |
| Field / PINO | [Field/PINO 索引](field-physics/README.md) | 历史 admission 证据，不进入当前主线 |
| Query | [Query 索引](query/README.md) | 旧数据缩放记录，冻结 |
| 环境、导入与数据生成记录 | [数据来源索引](data-provenance/README.md) | 作为机器运行与来源证据保留 |
| 其他 smoke 与历史材料 | [历史档案](../历史档案.md) | 不再扩张为长篇结果报告 |

新结果在所属领域的证据页解释实际比较，影响当前判断时更新领域结论。总览从各领域手工维护的结论表生成，完整日志和指标保留在运行目录。
