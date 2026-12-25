# 交易策略目录 / Trading Strategies

本目录存放 **自然语言交易策略文件**（YAML 格式）。系统启动时自动加载此目录下所有 `.yaml` 文件。

对用户和文档，我们继续把这些能力称为“策略”；在代码、配置和 API 字段里，它们统一命名为 `skill`，你可以把它理解为“可复用的策略能力包”。

## 如何编写自定义策略（Strategy Skill）

只需创建一个 `.yaml` 文件，用中文（或任意语言）描述你的交易策略即可，**无需编写任何代码**。

### 最简模板

```yaml
name: my_strategy          # 唯一标识（英文，下划线连接）
display_name: 我的策略      # 显示名称（中文）
description: 简短描述策略用途

instructions: |
  你的策略描述...
  用自然语言写出判断标准、入场条件、出场条件等。
  可以引用工具名称（如 get_daily_history、analyze_trend）来指导 AI 使用哪些数据。
```

> **默认只读工具白名单**：当策略省略 `required_tools`（或配置为空列表）时，`SkillAgent` 不会暴露全局全部工具，而是默认收敛到以下 8 项核心只读个股分析工具：`get_daily_history`、`analyze_trend`、`get_realtime_quote`、`calculate_quant_factors`、`get_chip_distribution`、`get_stock_info`、`get_sector_rankings`、`search_stock_news`。若策略正文需要上述范围之外的其他工具（例如大盘指数、深度情报或财务指标），请在 `required_tools` 中显式声明，例如：
>
> ```yaml
> required_tools:
>   - get_daily_history
>   - analyze_trend
>   - get_market_indices
>   - search_comprehensive_intel
> ```

### 完整模板

```yaml
name: my_strategy
display_name: 我的策略
description: 简短描述策略适用的市场场景

# 策略分类：trend（趋势）、pattern（形态）、reversal（反转）、framework（框架）、quant（量化因子）
category: trend

# 关联的核心交易理念编号（1-7），可选
core_rules: [1, 2]

# 策略需要使用的工具列表，可选
# 可用工具：get_daily_history, analyze_trend, calculate_quant_factors, get_realtime_quote,
#           get_chip_distribution, get_sector_rankings, search_stock_news, get_stock_info
required_tools:
  - get_daily_history
  - analyze_trend

# 可选别名（用于 /ask 等自然语言技能选择）
aliases: [我的战法, 我的模型]

# 以下元数据用于驱动默认行为（可选）
# default_active: 是否属于默认激活技能集
# default_router: 是否属于路由 fallback 技能集
# default_priority: 默认展示/排序优先级，数值越小越靠前
# market_regimes: 该技能优先适配的市场状态标签
default_active: true
default_router: false
default_priority: 100
market_regimes: [trending_up]

# 策略详细说明（自然语言，支持 Markdown 格式）
instructions: |
  **我的策略名称**

  判断标准：

  1. **条件一**：
     - 使用 `analyze_trend` 检查均线排列。
     - 描述你期望看到的趋势特征...

  2. **条件二**：
     - 描述量能要求...

  评分调整：
  - 满足条件时建议的 sentiment_score 调整
  - 在 `buy_reason` 中注明策略名称
```

### 核心交易理念参考

| 编号 | 理念 |
|------|------|
| 1 | 严进策略：乖离率 < 5% 才考虑入场 |
| 2 | 趋势交易：MA5 > MA10 > MA20 多头排列 |
| 3 | 效率优先：量能确认趋势有效性 |
| 4 | 买点偏好：优先回踩均线支撑 |
| 5 | 风险排查：利空新闻一票否决 |
| 6 | 量价配合：成交量验证价格运动 |
| 7 | 强势趋势股放宽：龙头股可适当放宽标准 |

## 自定义策略目录

除了本目录（内置策略），你还可以通过环境变量指定额外的自定义策略目录：

```env
AGENT_SKILL_DIR=./my_skills
```

系统会同时加载内置策略和自定义策略。如果名称冲突，自定义策略覆盖内置策略。

环境变量名仍然是 `AGENT_SKILL_DIR`，这是内部统一命名后的配置入口；在产品语义上，它依然表示“自定义策略目录”。

## 策略画像（STRATEGY_PROFILE）

除了逐个选择技能，还可以通过全局环境变量 `STRATEGY_PROFILE` 一次性切换整套分析哲学：

| 取值 | 含义 | 激活技能 | 评分口径 |
|------|------|----------|----------|
| `bottom_reversal`（默认主策略） | 底部放量反转，逆势左侧博弈 | `bottom_volume` | 需“持续下跌 + 量能异动 + 价格企稳”三条件；仓位 2-3 成、严格止损、空头排列不否决 |
| `trend` | 趋势交易，右侧确认 | `bull_trend` | 传统硬趋势表；空头排列一票否决 |
| `value` | 价值/左侧，允许控制下的左侧分批试仓 | `growth_quality` + `bottom_volume` | 空头排列仅扣分不否决；估值/业绩加分；左侧买入必须带止损+证伪条件，且要求结构化基本面可核验 |
| `balanced` | 趋势与价值均衡 | `bull_trend` + `growth_quality` | 趋势与价值双条件打分，共振才给买入 |

```env
# 默认即为底部反转；如需切换其它画像再显式设置
STRATEGY_PROFILE=bottom_reversal
```

说明：

- **默认 `bottom_reversal`（底部反转/底部放量）**，即“主策略”；显式设置 `STRATEGY_PROFILE` 可切换，非法值会回落到 `bottom_reversal` 并告警。
- 想恢复旧的趋势默认：设置 `STRATEGY_PROFILE=trend` 即可（一键回滚）。
- 该画像只在**没有显式选择技能**（未设置 `AGENT_SKILLS` / 请求未指定技能）时生效；显式选技能始终优先。
- 与风险画像 `decision_profile`（`conservative|balanced|aggressive`）**正交**：`STRATEGY_PROFILE` 决定“看什么”，`decision_profile` 决定“下手多重”，可任意组合（如 `value` + `conservative`）。
- **回滚**：取消设置该变量或改回 `trend` 即可恢复默认行为。
