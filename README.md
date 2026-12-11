# Maxwell Operations Toolkit

> 简体中文：[README.zh-CN.md](README.zh-CN.md)

## First-time visitor

This Python learning toolkit demonstrates how container-handling job inputs can produce an explainable illustrative workload or cost estimate. It is separate from actual Maxwell operating records and commercial quotations.

[Try the workload lab](https://maxwell-operations-toolkit.vercel.app/workload.html) · [Calculation assumptions](docs/ASSUMPTIONS.md) · [Separate operations case](https://authority-engine-app.vercel.app/maxwell-excel)

**What is established:** Teaching assumptions are invented; the toolkit does not use actual rates or customer records and is not a live quoting system.

[Browse the complete portfolio](https://github.com/AndrewLamSingapore#selected-projects).


[**Open the published learning-project page**](https://maxwell-operations-toolkit.vercel.app/) · [**Try the local workload lab**](https://maxwell-operations-toolkit.vercel.app/workload.html) · [**Try the separate browser demonstration**](https://authority-engine-app.vercel.app/maxwell-excel) · [**Inspect the Python source**](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit)

**Milestone 1: runnable Python container quotation estimator**

An original learning project for **Maxwell Excel Service Pte. Ltd.**, Singapore. It translates Python fundamentals—input, strings, loops, functions, validation, error handling and testing—into a transparent container-handling estimator. This is an **illustrative prototype**, not a commercial quoting system or deployed AI product.

## Public verification pathway

[Portfolio public Trust Centre](https://authority-engine-app.vercel.app/about#trust) · [Dated public browser audit history](https://github.com/AndrewLamSingapore/authority-engine/actions/workflows/live-public-browser-evidence.yml) · [Ecosystem evidence profile](https://github.com/AndrewLamSingapore).

Authority Engine's live browser evidence pipeline captures its public production surface using Chromium and WebKit. Its permanent navigation and recurring checks are tracked in [PR #181](https://github.com/AndrewLamSingapore/authority-engine/pull/181). These links are a shared discovery pathway, not a claim that this repository's latest deployed revision was tested by that pipeline. Inspect the owning project's source, current CI and deployment separately. No private data, runtime authority or product ownership is transferred.

## How it works — public engine and evidence

**Explainable Python learning toolkit for 20ft/40ft container workload estimates, input validation and illustrative cost breakdowns.**

**Decision/data flow:** Operator inputs → validation → illustrative throughput and worker-hours → billable hours, labour, mobilisation and markup → CLI/JSON output → separate commercial review.

**Inspect the implementation:** [Demo policy](config/demo_policy.json), [assumptions](docs/ASSUMPTIONS.md), [Python implementation](maxwell_toolkit), [tests](tests).

**Reproduce and understand the limits:** Run `python -m unittest discover -s tests -v`. Invented teaching assumptions; no actual rates, customer data, storage, GST, waiting charges or measured business outcomes.

[Public CI history](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/actions) · [Reviewed source revision](https://github.com/AndrewLamSingapore/maxwell-operations-toolkit/tree/5ec27d91cf3b1b0ea45c322d436c96bb452fbe3d). Source, CI, deployment and independent outcomes are distinct. Public algorithms and tests are inspectable; private records, secrets and protected runtime contents remain protected. AI-assisted development is not a claim of unaided authorship.

## Company and services

**Maxwell Excel Service Pte. Ltd.** (Singapore UEN **202441264C**) supports job-based stuffing and unstuffing of **20ft and 40ft containers** in Singapore. Service quotations consider the operation, container quantity, SKU and handling complexity, work location, required date and site access or waiting conditions.

- [Company services and business enquiries](https://authority-engine-app.vercel.app/maxwell-excel)
- [Maxwell LinkedIn company profile](https://www.linkedin.com/company/maxwell-excel-service-pte-ltd/)

Operational analytics and AI-assisted planning are exploratory development directions. This learning toolkit uses invented teaching assumptions and is **not** a live commercial quotation system.

## Features

- 20ft and 40ft container job scoping; stuffing or unstuffing.
- Operator-entered cartons, SKU count, crew size and handling category.
- Clear errors for incomplete, negative, nonnumeric or inconsistent inputs.
- Configurable demonstration assumptions, separated from the calculation code.
- Explainable worker-hour, billable-hour, labour, mobilisation and markup breakdown.
- Interactive mode and JSON output for later dashboard/cloud integration.
- No account, database, telemetry or customer identifiers. **No data is stored.**

## Run in Python or VS Code

1. Install Python 3.10 or newer.
2. Open this folder in VS Code or a terminal.
3. Run:

   ```bash
   python -m maxwell_toolkit
   ```

4. Enter job details at the prompts. The program prints an illustrative estimate.

Or run a single job with flags:

```bash
python -m maxwell_toolkit --operation unstuff --size 40ft --cartons 800 --skus 20 --crew 4 --special-handling
```

For future integrations, use `--json`:

```bash
python -m maxwell_toolkit --operation stuff --size 20ft --cartons 200 --skus 5 --crew 3 --json
```

The demo configuration is in [`config/demo_policy.json`](config/demo_policy.json). **All amounts and throughput assumptions are invented for teaching. They are not Maxwell's actual rates or job performance.** For local experiments, make a separate `config/private_*.json` (ignored by Git) and pass it using `--policy PATH`. Never commit actual commercial rates or customer data.

## 中文作业量实验室 · Chinese workload lab

中文界面与英文界面共用同一套确定性计算逻辑，并与 Python 教学估算器进行数值一致性测试。无需账号、云端人工智能或客户数据；不用于商业报价。候选页面 `public/workload-zh.html`，生产发布与真实设备无障碍验收另行确认。

## Standalone browser workload lab

Serve `public/` locally with `python -m http.server 8000 --directory public`, then open `http://localhost:8000/workload.html`. The bounded teaching calculation uses exact integer arithmetic, requires no account or AI credentials, and shows workload only, not rates or quotes. The Python/JavaScript parity test runs with Node.js available and checks 48 fixtures against the owning estimator. The browser does not require Node.js.

## Run tests

```bash
python -m unittest discover -s tests -v
```

No third-party package is required to run the tool or its tests. The optional `pyproject.toml` lets you install a `maxwell-quote` command later using `pip install -e .`.

## Scope and limitations

- The `container_size` and `operation` are recorded for job context; no hidden size-based price multiplier is applied.
- Worker-hour assumptions are intentionally simplified. No route, site access, waiting, equipment, unloading height, overtime or actual productivity measurement is used.
- GST, waiting and site-specific charges are excluded. All totals need commercial review.
- The Python application is **not connected** to Maxwell's live operations, customer data or a production cloud service. Its GitHub Actions workflow runs automated tests; the Authority Engine website presents a separate, browser-only workload demonstration using the same invented throughput assumptions.
- Any future public calculator should require reviewed rates, permissions and security controls before client use.

Read [Calculation assumptions](docs/ASSUMPTIONS.md) and [Safe-publication guidelines](SECURITY.md) before extending it.

## Roadmap

- [x] **M1:** Interactive CLI, transparent policy, validation, automated tests.
- [ ] **M2:** Compare against permissioned, anonymised historical job records and revise assumptions.
- [ ] **M3:** Operator-only browser interface and job log, with authentication and audit events.
- [ ] **M4:** Secure cloud deployment, monitoring and backup procedure.
- [ ] **M5:** Controlled forecasting experiments; publish only independently verified outcomes.

**Company website and browser demonstration:** [Maxwell Excel Service Pte. Ltd.](https://authority-engine-app.vercel.app/maxwell-excel)

## Maxwell business enquiries

For commercial container stuffing or unstuffing work, contact **Maxwell Excel Service Pte. Ltd.** directly:

- Telephone: [+65 9445 2260](tel:+6594452260)
- Email: [maxwell1008acc@gmail.com](mailto:maxwell1008acc@gmail.com)
- [Company LinkedIn page](https://www.linkedin.com/company/144171349/)

The Python toolkit and browser workload demonstration remain educational prototypes, not commercial quotation tools.

## Cinematic experience standard

[Shared Authority cinematic design standard](https://github.com/AndrewLamSingapore/authority-engine/blob/main/docs/CINEMATIC-STANDARD.md) · [Cinematic showcase source](https://github.com/AndrewLamSingapore/authority-engine/blob/main/src/pages/CinematicShowcase.jsx).

The practical estimator and its explainable calculations remain the priority. Use restrained diagrams, clearly labelled synthetic examples and the separate public portfolio for visual storytelling. Do not use generated or edited imagery as proof of actual jobs or measured business outcomes.

<!-- portfolio-cinematic-alignment-20261202 -->
## The wider journey — from experience to possibility

Practical Python learning from container workload and operational decisions; illustrative estimates are not quotations. This is one chapter in Andrew Lam's wider work connecting operations experience, applied AI, scientific curiosity and ongoing cloud engineering learning.

[Follow the cinematic journey](https://authority-engine-app.vercel.app/cinematic) · [Inspect operating evidence](https://authority-engine-app.vercel.app/evidence) · [Explore the complete GitHub portfolio](https://github.com/AndrewLamSingapore) · [Connect on LinkedIn](https://www.linkedin.com/in/lam-teck-sing-andrew-79886719/)

Sky Tablet's Project Genesis and Authority Engine's updated cinematic journey have been merged in source; deployment and independent acceptance remain separate. Each product retains ownership of its source, data, runtime and release gates. No new private integration, commercial availability or verified outcome is implied by this narrative alignment.
<!-- /portfolio-cinematic-alignment-20261202 -->

## Independent portable Python application / 独立 Python 应用

From this reviewed candidate, create an explicitly allowlisted, reproducible ZIP application:

```sh
python scripts/build_portable.py --output release/maxwell.pyz
python -I -S release/maxwell.pyz --operation unstuff --size 40ft --cartons 800 --skus 20 --crew 4 --json
```

Copy the `.pyz` file and separately trusted SHA-256 receipt to another machine with Python 3.10+. No pip, setuptools, Node.js, model, account or internet is required to execute the estimator. The optional editable install still exists. The portable regression compares the source and archived execution with site-packages excluded, verifies reproducible contents and invalid input rejection. This is not a test of every physical device or its network isolation. Only the teaching policy is bundled; private policy and commercial records are excluded. Browser interfaces remain separate.

中文说明：无需安装第三方 Python 包。使用 Python 3.10 或更新版本执行 `.pyz` 文件即可运行教学估算器。仅包含虚构教学参数，不用于商业报价。


## Technical interview and independent reproduction

[Technical assessment, reproduction exercise and reviewer criteria](TECHNICAL_ASSESSMENT.md). Independent execution and interview results are not yet certified.
