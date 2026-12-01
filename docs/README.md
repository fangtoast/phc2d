---
title: 文档目录
summary: 从仓库浏览 docs 时按使用任务和研究领域查找文档。
page_type: landing
status: draft
audience: 研究使用者、开发者与 AI 协作者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L4
---

<!--
  Compact repository navigation for phc2d docs.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 文档目录

从需要完成的任务开始，或按研究方向查看方法、规划和结果。

[第一次预测能带](开始/第一次正向预测.md) · [用 MPB 回放已有候选](指南/MPB回放已有候选.md) · [生成与排序候选](指南/逆向候选与回放.md)

[当前结论](结果/README.md) · [逆向设计下一步](inverse/planning/README.md) · [参数与 API](参考/README.md)

## 按章节阅读

[开始使用](开始/README.md) → [数据建设](data/README.md) → [正向预测](forward/README.md) → [逆向设计](inverse/README.md) → [物理验证](physics/README.md) → [参考手册](参考/README.md) → [研究索引](结果/README.md) → [工程维护](engineering/README.md)

下表按常见任务提供直达入口。

| 阅读目标 | 入口 |
|---|---|
| 查找实现、了解架构及后续迁移 | [核心代码导航](参考/核心代码导航.md) · [系统架构](参考/系统架构.md) · [架构迁移计划](engineering/planning/架构调整与迁移计划.md) |
| 项目全景与当前研究主线 | [文档首页](index.md) |
| 当前实验、结论、状态与 Experiment ID | [当前结果](结果/README.md) |
| 结果对应的 run、metrics 与 solver 证据 | [实验与证据库](results/README.md) |
| 研究概念与稳定方法 | [概念](概念/README.md) · [方法](方法/README.md) |
| 实验协议与长期计划 | [实验协议与决策记录](planning/README.md) |
| 从目标频率反求多种晶胞 | [生成式逆向研究方案](inverse/planning/生成式逆向/逆向设计研究方案.md) |
| 纯代理、MPB 代理校正与制造鲁棒逆向 | [可微代理与物理反馈研究](inverse/planning/鲁棒带隙逆向/研究总方案.md) |
| 开始使用与具体操作 | [开始](开始/README.md) · [指南](指南/README.md) |
| 日常维护、CI/WSL 与版本发布 | [维护与发布](指南/维护与发布.md) · [仓库治理与维护](engineering/planning/仓库治理与维护.md) |
| CLI、schema、模型身份与公式合同 | [参考](参考/README.md) |
| 被取代计划、旧报告与阶段记录 | [历史档案](历史档案.md) |

冲突时，以实际运行/求解器制品、当前代码配置和测试为强证据；计划和综合报告不能单独证明实验完成。人机协作边界见[协作治理](collaboration.md)，工程与文档约定见[工程约定](conventions.md)。
