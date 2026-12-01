---
title: 参考手册
summary: 汇总系统边界、命令入口、数据模式、运行产物、模型身份与公式指标。
page_type: landing
status: draft
audience: 复现执行者、模型开发者与证据审阅者
owner: 研究生维护
last_reviewed: 2026-08-13
reading_time: 4 minutes
primary_layer: L4
---

<!--
  Reference landing page for the phc2d documentation site.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# 参考手册

[稳定 Python API](API.md) · [参考文献](参考文献.md)

已知参数名、命令或产物时，从本章核对输入、默认值、维度和用法。需要具体实验的取值时，从[当前结果](../结果/README.md)进入对应批次的证据页。

## 接口与配置 { #interfaces-and-config }

从 [TargetSpec](TargetSpec.md) 查目标的极化、波矢数和频率单位，再到[稳定 Python API](API.md)查构造器和函数签名。[公共 API 与兼容性](公共API与兼容性.md)列出接口约定，[CLI 与配置](CLI与配置.md)对应命令入口和配置字段。

## 数据与指标 { #data-and-metrics }

[数据模式与运行产物](数据模式与运行产物.md)用于核对字段、数组形状和输出文件。[公式与指标](公式与指标/README.md)解释单位、归一化频率和评价指标。

## 实现索引 { #implementation-index }

[核心代码导航](核心代码导航.md)把任务关联到实现模块，[参考文献](参考文献.md)记录方法与公式出处。下表汇总其他专题。

| 需要确认的问题 | 入口 |
| --- | --- |
| 系统由哪些模块组成，依赖如何隔离 | [系统架构](系统架构.md) |
| 从哪个命令或配置开始 | [CLI 与配置](CLI与配置.md) |
| 数据、shape 和运行目录遵循什么约定 | [数据模式与运行产物](数据模式与运行产物.md) |
| 模型名称代表实现、注册还是证据 | [模型目录](模型目录.md) |
| 方法章节对应哪些源码入口 | [核心代码导航](核心代码导航.md) |
| 哪些 Python 名称属于首批稳定 API | [公共 API 与兼容性](公共API与兼容性.md) · [TargetSpec 用法与字段](TargetSpec.md) |
| 公式、符号、单位与指标如何定义 | [公式与指标](公式与指标/README.md) |
| 冻结频谱的相对 L²、MSE/RMSE 和 P95 如何补算 | [频谱多指标合同](频谱多指标合同.md) |
| 正式结果与计划需要哪些元数据 | [文档元数据](文档元数据.md) |
| 大型科研软件项目有哪些可借鉴的维护实践 | [大型科学计算项目维护经验](大型科学计算项目维护经验.md) |

## 使用原则

- 先从 metadata、schema 或 config 读取 shape，不把 `16x16`、`31`、`10` 当作通用常量。
- 把实现存在、registry 可见、checkpoint 可用和正式验证分别记录。
- 把 surrogate 指标、物理回放指标与运行成本分栏报告。
- 以命令帮助和当前代码为接口真相，以日期报告为证据快照。
