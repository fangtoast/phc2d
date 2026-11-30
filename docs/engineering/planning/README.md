---
title: 工程总体计划
summary: 按阶段维护源码职责、历史接口和研究文档。
page_type: plan
status: draft
audience: 研究使用者与项目维护者
owner: 研究生维护
last_reviewed: 2026-11-30
reading_time: 2 minutes
primary_layer: L4
plan_state: active
effective_date: 2026-11-30
superseded_by: null
related_results: []
---

<!--
  按阶段维护源码职责、历史接口和研究文档。
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 工程总体计划

目标是让新工作能找到负责模块，让已发表结果和已有作业仍能复查。

| 阶段 | 主要工作 | 判断依据 |
|---|---|---|
| 梳理源码主干 | 分开训练、评估、逆向提案及物理回放的职责 | 基线 `ba63fd9a` 的公共接口与依赖检查见[工程核验结果](../results.md) |
| 整理研究文档 | 用领域首页连通方法、规划与证据 | 从首页到逆向结论至多三次点击，批次清单可重新生成 |
| 按调用方复核外围模块 | 逐项核对旧导入、历史作业与权重恢复 | 每项迁移都有可用的新入口和针对原用法的验证 |

当前审阅[逆向领域样板](../../inverse/README.md)的阶段安排与证据查阅路径。长期治理约定见[仓库治理与维护](仓库治理与维护.md)。
