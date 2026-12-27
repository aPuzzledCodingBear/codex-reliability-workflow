# Codex 可靠性工作流

[English](README.md)

面向复杂多步骤任务的可移植个人配置：按风险选择流程，结合版本化原始目标、事实查证、风险触发和独立设计/执行审计，在合理总成本下减少重大错误。目前不声称达到任何数值错误率。

## 工作流程

- **L0 直接处理**：简单问答、纯同步、可逆且可直接验证的改动。必要时核实事实，不开完整复核。
- **L1 标准**：边界明确的多步任务，简短基线→设计→执行→验证；关键分歧时增加独立审查。
- **L2 完整**：整项目托管、多阶段依赖、验证困难或错误代价高，复杂性评估→第一性原理检查单→设计→并行设计评审→执行→并行设计执行审计→交付。两路独立审，必要时加反例第三审。立项/恢复、设计放行、交付前对照原始目标；事实异常局部核证，目标/关键前提/验收替换触发第一性复核，必要时仅重做受影响设计。

详细见 [POLICY.md](POLICY.md) 和 [WORKFLOW.md](WORKFLOW.md)。已有项目下次实质性工作时才补缺，不批量迁移。无关键证据标 UNVERIFIED，有反证标 FAIL，不按多数投票。已授权范围自主执行，重大用户决定或需要批准的动作仍按规则确认。

L2 在接入的执行与交付入口使用[可执行放行门](GATE.md)：原始意图不一致、旧授权、评审分歧、验收缺证/失败或候选变化均阻断。L0 与常规 L1 仍走轻量流程。运行 `python3 -B -m unittest discover -s tests` 验证安装后的入口和脱敏正负例。

## 持续项目监督

对于未结束的托管项目，根据真实任务结果主动接续，不等待用户追问进度。优先完成回调；必要且平台支持时才用有界定时检查兜底，私有记录真实下一动作回执或可核实的恢复条件。接续状态（ACTIVE／CHECK／REPAIR／WAIT／DECISION／DONE／NO-GO）与原有验收门配合，不新增审批流程。见[私有接续记录与过早停工审计](WORKFLOW.md#continuous-supervision-and-recovery)。局部缺陷不等于整项目终止。这里只配置行为与调度协议，不安装调度器，也不保证所有客户端或托管平台都能强制执行接续。

## 安装

需要 Python 3.11+，以及支持当前自定义代理配置格式的本地 Codex 客户端。安装前请检查源码。

```sh
git clone https://github.com/aPuzzledCodingBear/codex-reliability-workflow.git
cd codex-reliability-workflow
python3 install.py --policy-only --dry-run
python3 install.py --policy-only
```

通过 `--target PATH` 指定 Codex home；默认读取 `CODEX_HOME`，未设置时使用 `~/.codex`。安装后新建会话或重启客户端；已有会话可能仍保留旧指令。

`--policy-only` 仅更新版本化规则及证据工作流，所有模型、角色和其他客户端配置保持不变。如果省略该选项，原有完整安装器在全局 `AGENTS.md` 及已有的 `AGENTS.override.md` 中合并带标记规则，安装九个角色及 `reliability/WORKFLOW.md`，允许最多三个子代理，并将主模型和默认子代理设为 `gpt-6.2-sol`、medium 推理。保留其他指令和权限、认证、供应商、MCP、插件等设置。写入前备份原文件，重复安装不会重复添加规则。

对整个 TOML 解析结果核对，只允许预定的设置变化；不支持的布局在写入前停止，避免误改字符串中的内容。

## 模型分工

| 角色 | 请求模型 | 推理强度 |
| --- | --- | --- |
| 主编排、普通执行代理 | `gpt-6.2-sol` | medium |
| 困难任务规划代理 | `gpt-6.2-sol` | high |
| 计划审查、验收及增强审计 | `gpt-6.2-astra` | high |
| 明确、低风险的轻量代理 | `gpt-6-luna` | medium |
| 视觉理解、电脑操作专项代理 | `gpt-6.1-terra` | medium |

这些是请求配置，不代表已验证模型可用。若没有对应模型，请明确选择可用替代，修改 `POLICY.md` 和角色 TOML 后重新安装。若更换主模型或默认子代理模型，还需修改 `install.py` 中的设置及语义保留校验预期。不能静默降低审核模型。模型名称与配置支持可能随客户端版本变化。

## 多设备

在**每个独立执行任务的设备**上安装。远程控制已配置主机的客户端使用该主机配置。本包不自动同步设备，也不配置远程访问。规则更新后，各主机拉取并执行 policy-only 更新；只有明确需要其中的模型与角色时再使用完整安装器。

托管的 ChatGPT Work／网页会话不读取本地文件。受管理的规则、项目指令和显式覆盖可能影响实际行为。

## 证据、隐私与恢复

`WORKFLOW.md` 定义任务记录：需求 → 验收条件 → 方法 → 阈值 → 证据 → PASS／FAIL／UNVERIFIED。没有授权时不公开运行记录。

`<Codex home>/reliability/backups/<timestamp>/` 中的备份可能包含原有私密配置，**不要提交或上传**。原始提示诊断、本地验证报告、缓存和任务证据均不属于发布内容。发布前检查了源码中的凭据、个人路径、联系方式及设备记录；检查有范围限制，不能保证发现一切秘密。

```sh
python3 -m unittest discover -s tests -v
python3 install.py --dry-run
```

客户端支持时可用 `codex debug prompt-input` 检查指令加载。输出可能含私人上下文，不要公开。部分诊断子命令不接受 `--strict-config`。

恢复时查看备份中的 `manifest.json`：还原原有文件，仅移除其中记录的新建文件。安装后若修改过其他设置，先保留这些变化，不要直接覆盖为旧配置。

## 可靠性边界

这是行为指令，不是强制 CI 门禁、独立只读沙箱或统计证明。三名审核者一致通过不能证明错误概率很小。数值可靠性需要可信结果标签、明确任务类别的完整流程留出集评估、置信区间及分布漂移检查；同时记录完成率、未完成／拒绝交付与漏检错误。

放行门只强制约束已接入的入口；全局指令不拦截任意工具，不等于权限控制，示例 CI 也不等于 GitHub 强制合并检查。

## 参考资料

- [Codex 子代理](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [全局 AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- [设置与环境边界](https://learn.chatgpt.com/docs/developer-settings)
- [Conformal Risk Control](https://arxiv.org/abs/2208.02814)
- [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296)
- [长时任务智能体执行框架（Anthropic，2025年11月）](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)
- [Third Moment Research 长时智能体运行案例（OpenAI，2026年10月）](https://openai.com/index/third-moment-research/)

初次发布尚未选择许可证；公开仓库本身不等于授予开源许可。

模型选择与带日期的定价依据：[English / 中文](MODEL-SELECTION.md)。

实践研究笔记：[中文](ACCOUNTABLE-AGENTIC-WORK.zh-CN.md) · [English](ACCOUNTABLE-AGENTIC-WORK.md)。仅描述已观测的案例，未宣称已校准的效果。
