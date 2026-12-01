---
title: 实验协议与决策记录
summary: 查找各领域当前规划、实验协议和历史记录。
page_type: landing
status: draft
audience: 研究用户、复现执行者与项目维护者
owner: 研究生维护
last_reviewed: 2026-12-01
reading_time: 2 minutes
primary_layer: L4
---

<!--
  Transitional planning and protocol index for phc2d.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->


<a id="_2"></a>
<a id="_3"></a>
<a id="_4"></a>
<a id="_5"></a>
<a id="_6"></a>
<a id="仍可能约束后续工作的入口"></a>
<a id="冻结区"></a>
<a id="后续写入规则"></a>
<a id="正向补充实验与原始协议"></a>
<a id="跨领域研究主线"></a>

# 实验协议与决策记录

正向 Global–Local 已有[阶段结果](../forward/results.md)。当前两项工作衔接在同一份冻结的数据划分上。数据侧比较怎样花费 MPB 标注预算，设计侧检验相同生成预算下的目标命中。跨领域的优先级和待决事项见[项目地图](../../PROJECT_MAP.md)。

<a id="current-roadmaps"></a>

## 各领域研究规划 { #roadmaps }

| 研究环节 | 维护入口 |
|---|---|
| 逆向所需的数据 | [数据总体计划](../data/planning/README.md)维护选样对照、冻结划分、频率覆盖和新晶格的准入条件。 |
| 生成式硬件设计 | [逆向研究规划](../inverse/planning/README.md)维护生成条件、模型比较与整批复核，也保留已有晶胞的优化协议。 |
| 正向预测 | [正向总体计划](../forward/planning/README.md)维护全谱基线与消融；[面向逆向设计的正向代理](../forward/planning/面向逆向设计的正向代理.md)维护指定带边、候选排序和计算速度的改进对照。 |
| 物理验证 | [物理验证计划](../physics/planning/README.md)衔接数据和逆向计划中的带边、分辨率及阵列响应检查。 |
| 工程维护 | [工程总体计划](../engineering/planning/README.md)维护源码归属和复现检查；具体批次按[服务器与数据交接指南](../指南/超算物理任务.md#data-handoff)执行。 |

<a id="截稿前补充实验"></a>

## 从协议追到结果 { #protocols-and-history }

- 用[实验协议索引](../../experiments/research/README.md)查具体 Experiment ID、对照和执行条件。
- 用[当前结果](../结果/README.md)查可用于判断的结论，再进入[实验与证据库](../results/README.md)核对批次。
- 用[历史计划索引](历史计划索引.md)查已执行的协议、被替代的方案、阶段草稿及旧地址。

新阶段或工作包的决策写入负责领域的计划。涉及多个领域时，从其他领域链接到同一维护入口。
