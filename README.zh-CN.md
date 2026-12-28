[![Maxwell Operations Toolkit](docs/repository-banner.svg)](https://maxwell-operations-toolkit.vercel.app/)

# Maxwell Operations Toolkit

**让集装箱作业量可衡量，让估算有据可循。**

> English: [README.md](README.md)

## 初次访问

估算集装箱装卸作业所需工时。在浏览器实验室调整箱数、SKU 复杂程度和作业人数，比较人员配置方案。Python 学习工具另提供示例成本计算，两者均不用于商业报价。

[试用作业量实验室](https://maxwell-operations-toolkit.vercel.app/workload.html) · [计算假设](docs/ASSUMPTIONS.md) · [独立运营案例](https://authority-engine-app.vercel.app/maxwell-excel)

**当前边界：** 教学假设为虚构，不使用实际费率或客户记录，也不是在线报价系统。

[浏览完整作品集](https://github.com/AndrewLamSingapore/AndrewLamSingapore/blob/main/README.zh-CN.md#精选项目)。


[**打开已发布的学习项目页面**](https://maxwell-operations-toolkit.vercel.app/) · [**试用本地作业量实验室**](https://maxwell-operations-toolkit.vercel.app/workload.html) · [**试用独立浏览器演示**](https://authority-engine-app.vercel.app/maxwell-excel) · [**查看 Python 源码**](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit)

**里程碑 1：可运行的 Python 集装箱报价估算器**

为新加坡 **Maxwell Excel Service Pte. Ltd.** 打造的原创学习项目。它将 Python 基础——输入、字符串、循环、函数、校验、错误处理与测试——转化为一个透明的集装箱处理估算器。这是一个**示例性原型**，并非商业报价系统或已部署的 AI 产品。

## 公开验证路径

[作品集公开信任中心](https://authority-engine-app.vercel.app/about#trust) · [带日期的公开浏览器审计历史](https://github.com/AndrewLamSingapore/authority-engine/actions/workflows/live-public-browser-evidence.yml) · [生态证据档案](https://github.com/AndrewLamSingapore)。

Authority Engine 的在线浏览器证据流水线使用 Chromium 与 WebKit 捕获其公开生产界面。其固定导航与定期检查记录在 [PR #181](https://github.com/AndrewLamSingapore/authority-engine/pull/181)。这些链接是共享的发现路径，并非声称本仓库的最新部署修订已通过该流水线测试。请分别检查所属项目的源码、当前 CI 与部署。不转移任何私有数据、运行时权限或产品所有权。

## 工作原理 —— 公开引擎与证据

**可解释的 Python 学习工具包，用于 20 英尺/40 英尺集装箱作业量估算、输入校验与示例性成本拆分。**

**决策/数据流：** 操作者输入 → 校验 → 示例性吞吐与工时 → 计费工时、人工、动员与加价 → CLI/JSON 输出 → 单独商业复核。

**查看实现：** [演示策略](maxwell_toolkit/demo_policy.json)、[假设](docs/ASSUMPTIONS.md)、[Python 实现](maxwell_toolkit)、[测试](tests)。

**复现并理解其边界：** 运行 `python -m unittest discover -s tests -v`。教学假设为虚构；无真实费率、客户数据、存储、消费税、等候费或实测业务结果。

[公开 CI 历史](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/actions) · [已审查源码修订](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/tree/5ec27d91cf3b1b0ea45c322d436c96bb452fbe3d)。源码、CI、部署与独立结果是不同的事物。公开算法与测试可供审查；私有记录、密钥与受保护运行时内容保持受保护。AI 辅助开发并不等同于无人辅助的原创声明。

## 公司与服务

**Maxwell Excel Service Pte. Ltd.**（新加坡 UEN **202441264C**）支持新加坡境内 20 英尺与 40 英尺集装箱的按单装卸（stuffing/unstuffing）服务。服务报价会考虑操作类型、集装箱数量、SKU 与处理复杂度、工作地点、要求日期以及现场进出或等候条件。

- [公司服务与业务咨询](https://authority-engine-app.vercel.app/maxwell-excel)
- [Maxwell 领英公司主页](https://www.linkedin.com/company/maxwell-excel-service-pte-ltd/)

运营分析与 AI 辅助规划是探索性开发方向。本学习工具包使用虚构教学假设，**不是**在线商业报价系统。

## 功能

- 20 英尺与 40 英尺集装箱作业范围界定；装柜或卸柜。
- 操作者输入的纸箱数、SKU 数、作业人数与处理类别。
- 对不完整、负数、非数字或不一致输入给出清晰错误。
- 可配置演示假设，与计算代码分离。
- 可解释的工时、计费工时、人工、动员与加价拆分。
- 交互模式与 JSON 输出，便于后续仪表盘/云端集成。
- 无账户、数据库、遥测或客户标识。**不存储任何数据。**

## 在 Python 或 VS Code 中运行

1. 安装 Python 3.10 或更新版本。
2. 在 VS Code 或终端中打开本文件夹。
3. 运行：

   ```bash
   python -m maxwell_toolkit
   ```

4. 在提示符下输入作业详情。程序会打印示例性估算。

或带参数运行单个作业：

```bash
python -m maxwell_toolkit --operation unstuff --size 40ft --cartons 800 --skus 20 --crew 4 --special-handling
```

面向未来集成，使用 `--json`：

```bash
python -m maxwell_toolkit --operation stuff --size 20ft --cartons 200 --skus 5 --crew 3 --json
```

演示配置位于 [`maxwell_toolkit/demo_policy.json`](maxwell_toolkit/demo_policy.json)。**所有金额与吞吐假设均为教学虚构。它们不是 Maxwell 的实际费率或作业表现。** 本地实验请创建单独的 `config/private_*.json`（被 Git 忽略）并用 `--policy PATH` 传入。绝不要提交真实商业费率或客户数据。

## 中文作业量实验室 · Chinese workload lab

中文界面与英文界面共用同一套确定性计算逻辑，并与 Python 教学估算器进行数值一致性测试。无需账号、云端人工智能或客户数据；不用于商业报价。候选页面 `public/workload-zh.html`，生产发布与真实设备无障碍验收另行确认。

## 独立浏览器作业量实验室

用 `python -m http.server 8000 --directory public` 在本地提供 `public/`，然后打开 `http://localhost:8000/workload.html`。有界教学计算使用精确整数算术，无需账户或 AI 凭证，只显示作业量，不显示费率或报价。Python/JavaScript 对等测试在 Node.js 可用时运行，并将 48 个夹具与所属估算器比较。浏览器不需要 Node.js。

## 运行测试

```bash
python -m unittest discover -s tests -v
```

运行工具或其测试不需要第三方包。可选的 `pyproject.toml` 让你稍后可用 `pip install -e .` 安装 `maxwell-quote` 命令。

## 范围与限制

- `container_size` 与 `operation` 仅为作业情境而记录；不应用任何隐藏的按尺寸价格乘数。
- 工时假设有意简化。不使用路线、现场进出、等候、设备、卸货高度、加班或实际生产率测量。
- 消费税、等候与现场特定费用被排除。所有总额都需要商业复核。
- Python 应用**未连接**到 Maxwell 的实际运营、客户数据或生产云服务。其 GitHub Actions 工作流运行自动化测试；Authority Engine 网站使用相同的虚构吞吐假设提供独立、仅浏览器的作业量演示。
- 任何未来的公开计算器在客户使用前都应要求经过审查的费率、权限与安全控制。

扩展前请阅读[计算假设](docs/ASSUMPTIONS.md) 与[安全发布指南](SECURITY.md)。

## 路线图

- [x] **M1：** 交互式 CLI、透明策略、校验、自动化测试。
- [ ] **M2：** 与经授权、匿名化的历史作业记录比较并修订假设。
- [ ] **M3：** 仅操作者浏览器界面与作业日志，带认证与审计事件。
- [ ] **M4：** 安全云部署、监控与备份流程。
- [ ] **M5：** 受控预测实验；仅发布独立验证的结果。

**公司网站与浏览器演示：** [Maxwell Excel Service Pte. Ltd.](https://authority-engine-app.vercel.app/maxwell-excel)

## Maxwell 业务咨询

商业集装箱装柜或卸柜作业，请直接联系 **Maxwell Excel Service Pte. Ltd.**：

- 电话：[+65 9445 2260](tel:+6594452260)
- 邮箱：[maxwell1008acc@gmail.com](mailto:maxwell1008acc@gmail.com)
- [公司领英主页](https://www.linkedin.com/company/144171349/)

Python 工具包与浏览器作业量演示仍是教育原型，而非商业报价工具。

## 电影级体验标准

[共享 Authority 电影级设计标准](https://github.com/AndrewLamSingapore/authority-engine/blob/main/docs/CINEMATIC-STANDARD.md) · [电影级展示源码](https://github.com/AndrewLamSingapore/authority-engine/blob/main/src/pages/CinematicShowcase.jsx)。

实用估算器及其可解释计算始终是重点。视觉叙事应使用克制的图表、明确标注的合成示例，并借助独立公开作品集完成。不要用生成或编辑过的图像作为真实作业或实测业务结果的证明。

<!-- portfolio-cinematic-alignment-20261202 -->
## 更广阔的旅程 —— 从经验到可能

从集装箱作业量与运营决策中学习实用 Python；示例性估算并非报价。这是 Andrew Lam 更广泛工作中的一章，连接运营经验、应用 AI、科学好奇心与持续的云工程学习。

[关注电影级旅程](https://authority-engine-app.vercel.app/cinematic) · [查看运营证据](https://authority-engine-app.vercel.app/evidence) · [浏览完整 GitHub 作品集](https://github.com/AndrewLamSingapore) · [在领英上联系](https://www.linkedin.com/in/lam-teck-sing-andrew-79886719/)

Sky Tablet 的 Project Genesis 与 Authority Engine 更新后的电影级旅程已在源码中合并；部署与独立验收仍是分开的。每个产品都保留其源码、数据、运行时与发布关卡的所有权。这一叙事对齐并不暗示任何新的私有集成、商业可用性或已验证成果。
<!-- /portfolio-cinematic-alignment-20261202 -->

## 独立可移植 Python 应用 / 独立 Python 应用

从这个经审查的候选创建显式允许清单、可复现的 ZIP 应用：

```sh
python scripts/build_portable.py --output release/maxwell.pyz
python -I -S release/maxwell.pyz --operation unstuff --size 40ft --cartons 800 --skus 20 --crew 4 --json
```

将 `.pyz` 文件与单独可信的 SHA-256 回执复制到另一台装有 Python 3.10+ 的机器。执行估算器无需 pip、setuptools、Node.js、模型、账户或互联网。可选的可编辑安装仍然存在。可移植回归将源码与归档执行在排除 site-packages 的情况下比较，验证可复现内容与无效输入拒绝。这不是对每台物理设备或其网络隔离的测试。仅打包教学策略；私有策略与商业记录被排除。浏览器界面仍是分开的。

中文说明：无需安装第三方 Python 包。使用 Python 3.10 或更新版本执行 `.pyz` 文件即可运行教学估算器。仅包含虚构教学参数，不用于商业报价。