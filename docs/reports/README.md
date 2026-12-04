---
title: 综合报告与快照
summary: 当前跨实验专题总结、历史综合报告、解释性快照与精选图件的兼容入口。
page_type: landing
status: draft
audience: 研究用户、结果审阅者与项目维护者
owner: 研究生维护
last_reviewed: 2026-08-31
reading_time: 3 minutes
primary_layer: L4
---

<!--
  Frozen snapshot-report index for phc2d.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 综合报告与快照

本目录保存跨多个 Experiment ID 的专题综合解释，并保留历史长报告、解释性快照、模型清单和精选图件。普通实验结果仍进入[当前结果](../结果/README.md)和[实验与证据库](../results/README.md)；综合报告不能替代源 run 或独立结果页。

[研究图件与编辑源文件](图件索引.md)提供正式图件、矢量源与使用边界。

## 当前专题综合

| 报告 | 范围与边界 |
|---|---|
| [PHC 项目全景与研究讨论](PHC项目全景与研究讨论_20261204.md) · [单文件图文版 PDF](PHC项目全景与研究讨论_20261204.pdf) | 面向新合作者，覆盖数据与主动学习、九带对逆向、正向模型库、物理复核与待验证的方法假设 |
| [v51 生成式逆向设计阶段报告](生成式逆向设计阶段报告_20261202.md) | U-Net 频率配对、DiT 与 cVAE 几何诊断、接缝消融及 17 请求检索对照；区分未判定和 WSL 验收边界 |
| [前十条 TE 能带逆向设计测试报告](前十条TE能带逆向设计测试报告.md) | 固定周期 U-Net，在九个相邻带对测试 64 候选的工作频率交付与开隙能力 |
| [四域全模型测试与消融结果总表](EXP-FWD-031四域完整测试结果_20261029.md) | 历史十配置与 EXP-FWD-031 三配置的四域原域、交叉测试、新几何及核尺寸/混合分支消融；区分官方原生与历史 FNO/TFNO |
| [K5与F50四域论文结果对比](K5与F50四域论文结果对比_20261027.md) | 九模型及GL两种核；四来源重算原域、新几何、未见K和四域交叉，K20与原K5+K20混合训练分层补充 |
| [全模型论文数据完整汇总（含GL 3×3/7×7）](EXP-FWD-026-028全模型论文数据汇总_20261025.md) | 九模型及GL 3×3/7×7正式测试小表；7×7新增672/672个cell、224组三seed结果，validation单独追溯 |
| [模型结构图谱](模型结构图谱_20260909.md) | 基于当前 registry 和实现绘制 27 个注册模型，并单列最新 `global_local_band_operator_v1`；只说明 L2 架构，不新增性能或物理证据 |
| [工作频率与带隙探索总结](工作频率与带隙探索总结_20260831.md) | 汇总 EXP-FWD-012/014/015 与 EXP-PHY-005/006；区分理论频率、gap 标签、surrogate loss 和 real-MPB 证据 |

## 历史综合材料

| 现有内容 | 当前角色 | 长期去向 |
|---|---|---|
| [全胞双路线正向与逆向模型报告](全胞双路线正向与逆向模型报告_20260810.md) | 日期化实验综合快照 | `结果/` 或 `archive/`，本轮冻结 |
| [带隙、场与逆向设计说明](phc2d_bandgap_field_inverse_design_rationale_20260806.md) | 研究概念解释 | `概念/`，本轮冻结 |
| [项目地图历史快照](项目地图历史快照_20261126.md) | 2026-11-26 治理迁移前的项目地图与旧执行状态 | 仅供追溯，当前状态以 `PROJECT_MAP.md` 为准 |
| [项目完整介绍](phc2d_project_full_introduction_20260724.md) | 2026-07 项目快照 | `archive/`，本轮冻结 |
| [物理数据公式总手册](phc2d_physics_data_formula_guide_20260803.md) | 2026-08 长篇参考快照 | `参考/` 或 `archive/`，本轮冻结 |
| [模型状态清单](phc2d_model_inventory_v1.yaml) | 机器可读模型身份与证据边界 | 保留，仍由审计命令使用 |
| [旁支研究](side_project/README.md) | 历史旁支计划与调研 | `archive/`，本轮冻结 |

精选图件继续保留在 `reports/assets/`，并维持来源路径、SHA-256 与证据边界。普通 run 不应在这里生成长篇报告，reports 也不得成为“执行日志 → 更多报告”的默认阅读路径。
