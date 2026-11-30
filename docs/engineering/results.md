---
title: 工程核验结果
summary: 查阅当前源码职责、兼容入口与权重复核范围。
page_type: landing
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L4
---

<!--
  查阅当前源码职责、兼容入口与权重复核范围。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 工程核验结果


| 结论与条件 | 比较或验收门 | 决定与证据 |
|---|---|---|
| EXP-FWD-007 三个历史模型的固定 CPU 输出逐字节一致 | EXP-FWD-026 的 K5-Graded seed 0 缺少指定 SHA 权重 | 取回权重后核验 [证据](../planning/项目代码结构重构/架构调整与迁移计划.md) |
| CLI 绘图和数据子命令按调用加载科学依赖 | 公共入口与依赖方向已有合约测试 | 维护现有合约 [测试](../../tests/test_public_api_contracts.py) |

[工程总体计划](planning/README.md) · [公共接口](../参考/公共API与兼容性.md)
