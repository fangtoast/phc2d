<!--
  Stable project entrypoint for the unified phc2d research workspace.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->
# phc2d

**二维光子晶体数据生成、神经代理、逆向设计与 MPB 复核工具链。**

*A research toolkit for 2D photonic-crystal surrogate modeling and solver-verified inverse design.*

`phc2d` 面向二维光子晶体的计算与设计研究，将结构和材料表示、MPB 数据生成、神经代理训练、条件逆向设计以及真实求解器复核组织在同一个 Python 项目中。

## 研究路线

正向的 **Global–Local 能带代理**已完成阶段性研究，形成了冻结权重的跨域评估和全局、局部分支消融结果。当前重点是逆向设计。给定目标带对和频率，我们一方面要找到值得送去求解的晶胞，另一方面要让生成器直接给出满足目标的材料布局。[正向结果](docs/forward/results.md) · [项目地图](PROJECT_MAP.md)

| 工作 | 怎样判断有进展 |
|---|---|
| 数据生成与主动学习 | 在相同 MPB 求解预算下比较选样策略，检查稀缺目标能增加多少独立晶胞，以及新标签能否改善留出集上的预测。以正方晶格为起点，六方晶格和蜂窝结构各自建立原胞、波矢采样和求解验证。[数据规划](docs/data/planning/README.md#active-learning) · [晶格扩展条件](docs/data/planning/README.md#lattice-scope) |
| 生成式硬件设计 | 从带隙条件生成一批晶胞，比较 DDPM 中不同去噪网络（如 U-Net 和 DiT），用 MPB 复核筛选前的整批输出。已有起始晶胞时，也可走代理优化与物理反馈路线。[逆向规划](docs/inverse/planning/README.md) · [设计结果](docs/inverse/results.md) |

## 本地与服务器如何配合

本地工作站管理代码、实验配置和数据版本。大批量 MPB 标签或候选复算交给 **M9**；代理和生成模型的 GPU 训练、采样按数据所在位置和运行环境选择 **N40 或 N56**。训练端将冻结的候选编号、几何和目标交给求解端，取回逐候选能带、带边与求解状态。开发数据通过去重和划分检查后才能用于下一轮。正式验收使用 WSL `Ubuntu` 的 `meep_env`。[平台选择与操作](docs/指南/超算物理任务.md#server-routing) · [数据交接](docs/指南/超算物理任务.md#data-handoff)

## 主要能力

- 生成和检查带有结构、材料、k 点与求解器 provenance 的 MPB 数据。
- 训练和评估 Full-Wh、Continuous Query 与 TE Bloch eigenfield 代理模型。
- 根据目标能带生成多个候选结构，并执行合法性、去重和代理排序。
- 使用 real-MPB replay 复核逆向设计候选，区分代理指标与物理求解结果。
- 通过统一 CLI、研究配置和实验 profiles 组织数据、训练、评估、绘图与报告。



## 环境要求


| 用途                   | 要求                              |
| -------------------- | ------------------------------- |
| 基础接口与轻量工具            | Python 3.10+                    |
| 数据处理与模型训练            | `train` 可选依赖，包括 PyTorch、h5py 等  |
| 本地 MPB / Meep 与正式验收 | WSL `Ubuntu` + conda `meep_env` |


基础命令不会强制导入 PyTorch、MPB 或 Meep。Windows、Linux/WSL 和完整求解器环境说明见[快速上手](docs/getting-started.md)。

## 安装

```bash
git clone https://github.com/fangtoast/phc2d.git
cd phc2d
python -m pip install -e .
```

需要训练模型时安装可选依赖：

```bash
python -m pip install -e ".[train]"
```



## Quick Start

检查 CLI 和已注册模型：

```bash
python -m phc2d.cli --version
python -m phc2d.cli --help
python -m phc2d.cli models list
```



### Smoke example

下面的示例生成确定性的合成数据，并运行一次最小训练，用于检查数据、模型和运行产物链路：

```bash
python -m phc2d.cli data make-smoke --config configs/smoke/synthetic_dataset.yaml
python -m phc2d.cli forward train --config configs/smoke/forward_synthetic_res_mlp.yaml
```

> 该示例使用非物理合成数据，不代表论文复现、代理模型有效性或 MPB 物理验证。正式复现所需的数据、环境和证据等级见[复现指南](docs/reproducibility.md)。



`src/phc2d/` 按数据、模型、任务、求解器和运行服务组织。要从一个研究问题找到代码，可以从[方法知识库](docs/方法/README.md#method-map)或[核心代码导航](docs/参考/核心代码导航.md)进入。

## 项目组成

- **Data**：数据 schema、结构表示、k 路径、MPB 适配器和数据集检查。
- **Forward / Query / Field**：完整能带、连续查询和本征场代理模型。
- **Inverse / Replay**：条件候选生成、筛选、排序和真实求解器回放。
- **CLI / Configs / Experiments**：命令行接口、可复现实验配置和协议入口。

```text
src/phc2d/    公共 Python 包与 CLI
configs/      smoke 和 research 配置
experiments/  复现与研究实验 profiles
docs/         方法、复现、结果、规划和报告
tests/        单元测试与合约测试
```

完整数据集、模型权重和原始运行目录不随 Git 仓库发布。

## 文档

[正向预测](docs/forward/README.md) · [逆向设计](docs/inverse/README.md) · [数据建设](docs/data/README.md) · [工程维护](docs/engineering/README.md)

- [快速上手](docs/getting-started.md)：安装、环境和最小训练。
- [项目地图](PROJECT_MAP.md)：当前主线、结论、阻塞项与下一步。
- [完整文档目录](docs/README.md)提供方法、架构、公式、实验和结果索引。[论文如何进入知识库](docs/参考/参考文献.md#paper-intake)说明哪些思路值得进入对照实验。
- [复现指南](docs/reproducibility.md)：从接口检查到 real-MPB 验证的分级流程。
- [实验与配置](experiments/README.md)：实验 profiles；配置入口见 [configs/](configs/README.md)。



## 验证与协作

```bash
python -m pip install -e ".[dev]"
python -m pytest -q
python -m phc2d.cli report docs-audit --root README.md --strict
```

修改选样逻辑、模型接口或物理协议时，按[文档与源码如何同步](docs/collaboration.md#docs-source)找到对应的方法页、合约测试及实验协议。提交约定见[工程约定](docs/conventions.md)。
