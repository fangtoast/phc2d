---
title: 文档目录
summary: 从仓库浏览 docs 时按使用任务和研究领域查找文档。
page_type: landing
status: draft
audience: 研究使用者、开发者与 AI 协作者
owner: 研究生维护
last_reviewed: 2026-12-01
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

正向 Global–Local 已形成[阶段结果](forward/results.md)。新版[正向代理规划](forward/planning/面向逆向设计的正向代理.md)从真实错判定位网络组件和波矢采样误差，说明如何用 v51 比较损失、读出和局部支路。逆向设计可据此选择排序模型，梯度用途另做物理方向验证。

[第一次预测能带](开始/第一次正向预测.md) · [用 MPB 回放已有候选](指南/MPB回放已有候选.md) · [生成与排序候选](指南/逆向候选与回放.md)

[当前结论](结果/README.md) · [逆向设计下一步](inverse/planning/README.md) · [参数与 API](参考/README.md)

## 按章节阅读

[开始使用](开始/README.md) → [数据建设](data/README.md) → [正向预测](forward/README.md) → [逆向设计](inverse/README.md) → [物理验证](physics/README.md) → [参考手册](参考/README.md) → [研究索引](结果/README.md) → [工程维护](engineering/README.md)

下表按常见任务提供直达入口。

| 阅读目标 | 入口 |
|---|---|
| 为逆向设计补数据，比较主动与随机选样，扩展到新晶格 | [主动学习与比较条件](data/planning/README.md#active-learning) · [正方、六方与蜂窝](data/planning/README.md#lattice-scope) |
| 从目标训练生成器，判断整批设计能否命中 | [生成式硬件设计](inverse/planning/README.md#generative-design) · [已取得的物理结果](inverse/results.md) · [v51 图文阶段报告](reports/生成式逆向设计阶段报告_20261202.md) |
| 选择 M9、N40 或 N56，交接候选、数据和求解结果 | [服务器选择](指南/超算物理任务.md#server-routing) · [跨机数据交接](指南/超算物理任务.md#data-handoff) |
| 查找实现、了解架构及后续迁移 | [核心代码导航](参考/核心代码导航.md) · [系统架构](参考/系统架构.md) · [架构迁移计划](engineering/planning/架构调整与迁移计划.md) |
| 项目全景与当前研究主线 | [文档首页](index.md) |
| 当前实验、结论、状态与 Experiment ID | [当前结果](结果/README.md) |
| 结果对应的 run、metrics 与 solver 证据 | [实验与证据库](results/README.md) |
| 查方法原理、代码与文献；判断一篇新论文值得试什么 | [概念](概念/README.md) · [方法知识库](方法/README.md#method-map) · [论文处理实例](参考/参考文献.md#paper-intake) |
| 实验协议与长期计划 | [研究规划总览](planning/README.md) |
| 从目标频率反求多种晶胞 | [生成式逆向研究方案](inverse/planning/生成式逆向/逆向设计研究方案.md) |
| 纯代理、MPB 代理校正与制造鲁棒逆向 | [可微代理与物理反馈研究](inverse/planning/鲁棒带隙逆向/研究总方案.md) |
| 开始使用与具体操作 | [开始](开始/README.md) · [指南](指南/README.md) |
| 修改源码后同步文档、检查接口与发布 | [文档与源码如何同步](collaboration.md#docs-source) · [维护与发布](指南/维护与发布.md) |
| CLI、schema、模型身份与公式合同 | [参考](参考/README.md) |
| 被取代计划、旧报告与阶段记录 | [历史档案](历史档案.md) |

冲突时，以实际运行/求解器制品、当前代码配置和测试为强证据；计划和综合报告不能单独证明实验完成。人机协作边界见[协作治理](collaboration.md)，工程与文档约定见[工程约定](conventions.md)。
