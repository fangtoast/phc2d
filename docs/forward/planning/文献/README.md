---
title: Global–Local 正向改进文献目录
summary: 按带边预测、周期算子、排序、选样与 MPB 复核查询原始论文，下载可导入的 BibTeX。
page_type: reference
status: draft
audience: 研究者与论文作者
owner: 正向模型负责人维护
last_reviewed: 2026-12-12
reading_time: 2 minutes
primary_layer: L2
---

# Global–Local 正向改进文献目录

本目录收录 29 篇研究。[下载完整 BibTeX](参考文献.bib) 可取得题名、作者、发表信息、中文摘要和原文链接。原有三页笔记详解其中 18 篇，另补入 11 篇与重构有关的论文。按方法选择阅读时，先看[重构计划的论文与实验对照](../正向模型重构计划.md#references)，再用引用键查找完整书目。

| 要查的问题 | 论文与摘要 |
|---|---|
| 为什么先改损失与输出头，什么时候引入 Transformer 或物理解码？ | [首轮对照与选择规则](../正向模型重构计划.md#factorial) · [论文、DOI 与引用键](../正向模型重构计划.md#references) |
| 预测全布里渊区的带图、检验低秩输出头 | [Christensen 等的整谱回归](光子晶体与物理验证.md#optics-christensen) · [Wang 等的 POD–DeepONet](光子晶体与物理验证.md#optics-pod) |
| 定位交叉、内部波矢与采样造成的假带隙 | [自适应波矢采样](光子晶体与物理验证.md#optics-hp) · [MPB 求解方法](光子晶体与物理验证.md#optics-mpb) · [受对称性约束的谱解码](光子晶体与物理验证.md#optics-peano) |
| 设计全局、局部和等变算子 | [Li、Liu-Schiaffini、Helwig 等的三项架构研究](算子学习与主动选样.md#operator-architecture) |
| 优化靠前候选的排序，判断模型梯度是否可信 | [可微软排序与 Sobolev 训练](算子学习与主动选样.md#rank-gradient) · [二维光子晶体灵敏度学习](光子晶体与物理验证.md#optics-chen) |
| 减少主动学习所需的物理标签 | [光子晶体贝叶斯末层](光子晶体与物理验证.md#optics-lopez) · [深度集成与批量回归选样](算子学习与主动选样.md#active-selection) |
| 判断校正在新几何域能否继续使用 | [Ovadia 等的分布偏移评估](算子学习与主动选样.md#domain-calibration) |
| 判断更换损失改变了哪个内部组件，以及是否需要物理梯度 | [权重置换、粗物理解码与 GLOnet 的梯度来源](代理误差的定位与干预.md) |

光学论文的极化、波矢范围及监督量随条目说明。早期试验的来源和限制见[前期代理方案](../面向逆向设计的正向代理.md)，当前工作和采用判据见[正向模型重构计划](../正向模型重构计划.md)。
