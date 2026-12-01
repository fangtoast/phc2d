---
title: "项目代码结构重构"
summary: "路由面向可复用接口、稳定兼容层和模块边界的 L4 重构计划。"
page_type: landing
status: draft
audience: "项目维护者、实现者与代码审查者"
owner: "研究生维护，人工确认公共接口与迁移边界"
last_reviewed: 2026-11-30
reading_time: 3 minutes
primary_layer: L4
---

<!--
  Planning index for reusable code interfaces and structural refactoring.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 项目代码结构重构

正向与逆向的源码迁移属于 [PLN-ENG-001](../../engineering/planning/仓库治理与维护.md)。查找已落地的训练、评估、选样和回放代码，请读[核心代码导航](../../参考/核心代码导航.md)。计划与验收状态见[架构调整与迁移计划](../../engineering/planning/架构调整与迁移计划.md)。

## 当前计划

| 计划 | 主要问题 | 完成后的下一步 |
|---|---|---|
| [全胞代码可复用接口与模块重构](全胞代码可复用接口与模块重构计划.md) | 早期 Full-cell 重构设计与问题记录 | 现行批次和验收见[工程规划](../../engineering/planning/README.md) |

## 共同原则

- 一个领域概念只有一个权威实现；生成、求解、训练和绘图复用同一接口。
- 旧公共路径先保留为薄兼容层，迁移通过后再讨论废弃，不进行批量破坏性改名。
- 重构提交只改变组织，不同时改变算法、随机分布、schema、数据内容或科学结论。
- `torch`、`h5py`、SciPy、MPB 和 Meep 继续按职责延迟导入，基础 CLI 不依赖重环境。
- 每一阶段都必须在 WSL `Ubuntu` + conda `meep_env` 通过定向测试和兼容性验证。
