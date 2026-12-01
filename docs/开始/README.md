---
title: 开始使用
summary: 为第一次接触 phc2d 的研究使用者提供最短阅读路径。
page_type: landing
status: draft
audience: 第一次使用仓库的研究者、学生和开发者
owner: 研究生维护
last_reviewed: 2026-08-13
reading_time: 3 minutes
primary_layer: L4
---

<!--
  First-use route for the phc2d documentation site.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 开始使用

从新的仓库副本出发，本章先检查 Python 接口，再用合成晶胞得到第一组可读的能带预测。合成标签用于练习调用和检查产物。

## 最短路线

1. 按[安装与环境](安装与环境.md)选基础 Python 或训练环境。只有需要实际求解时才使用 WSL 中的 MPB/Meep 环境。
2. 按[第一次正向预测](第一次正向预测.md)生成合成数据、训练小模型并读取测试晶胞的频谱。
3. [快速上手](快速上手.md)汇总常用命令，可在切换数据或环境时回查。
4. 需要正式数据、checkpoint 或真实求解器时，按[分级复现](../指南/分级复现.md)核对准备条件。

## 成功标准

| 阶段 | 成功意味着 | 不意味着 |
|---|---|---|
| R0 | 包、CLI 与轻量 registry 可加载 | 训练、论文复现或物理验证 |
| R1 | 合成数据到训练产物的链路可执行 | 模型对真实物理任务有效 |
| R2 | 指定 surrogate 协议可复跑 | real-MPB 已通过 |
| R3 | 对应求解器 gate 通过 | 结论可无限推广到其他任务 |

不确定自己应运行哪一级时，先停在 R0，并核对所需数据、环境与授权。

## 基础概念

[项目全景](../概念/项目全景.md)串起数据、正向预测、逆向设计与验证。[光子晶体任务](../概念/光子晶体任务.md)说明各任务的输入和输出，[二维光子晶体与 Maxwell 方程](../概念/物理基础.md)解释周期介质、归一化频率与带隙。
