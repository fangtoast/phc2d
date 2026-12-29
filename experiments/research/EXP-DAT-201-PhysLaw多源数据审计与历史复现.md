---
title: EXP-DAT-201 PhysLaw 多源数据审计与历史复现
summary: 对齐 v51、EXP-INV-034/089/169/881/887 数据资产，完成周期 D4 去重、分组隔离、封存频率检查与历史关键指标复现。
page_type: experiment
status: draft
audience: 光子晶体研究者与实验复现者
owner: fangtoast
last_reviewed: 2026-12-23
primary_layer: L3
experiment_id: EXP-DAT-201
---

# EXP-DAT-201 PhysLaw 多源数据审计与历史复现

## 研究问题

现有已计算数据资产（`v51` 均衡集、`EXP-INV-034`、`EXP-INV-089`、`EXP-INV-169`、`EXP-INV-881`、`EXP-INV-887`）在统一材料/极化/求解协议下的真实独立样本量、跨源重叠度与分组结构是什么？8 个预留封存频率与 `EXP-INV-880` 盲测集是否严格隔离？历史关键实验 `156 / 160 / 169 / 177` 的核心统计量能否在当前本地产物上精确复现？

## 输入与隔离边界

- `v51` 几何与认证清单：`runs/20261201/EXP-INV-027_202612011735/source_data`（manifest SHA-256 `5480d3d6ee23be2586962a58f8069b29fe4dcd6491332b41c02cb0594cc4f5df`）
- `EXP-INV-034` 生成候选物理表：`runs/20261204/EXP-INV-034_202612041213/candidate_physical.csv`
- `EXP-INV-089` 速度/扩散生成库：`runs/20261213/EXP-INV-089_202612132221`
- `EXP-INV-169` 相位干预归档：`runs/20261219/EXP-INV-169_202612190558`
- `EXP-INV-156 / 160 / 177` 历史归档指标 JSON
- **硬隔离规则**：8 个 `reserved_requests` 封存频率（`±0.005` 区间）与 `EXP-INV-880` 盲测集严禁进入任何拟合或调参。

## 接受门控

- 输出统一数据资产清单、跨源周期平移 + D4 去重报告与按带对统计表。
- 8 个封存频率泄露检测违例数严格为 `0`。
- `156 / 160 / 169 / 177` 归档核心指标复现一致（误差 `< 1e-10`）。
- 零新增 MPB 求解消耗，零 GPU 消耗。

## 预期产物

- `runs/{yyyymmdd}/EXP-DAT-201_{YYYYMMDDHHmm}/` 下的 `config.resolved.yaml`、`run.meta.json`、`metrics.json`、`results.json`、`band_pair_inventory.csv`、`dedup_report.json`、`historical_reproduction.json`、`run.log`。
