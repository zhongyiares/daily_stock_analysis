# -*- coding: utf-8 -*-
"""
Shared defaults for trading skills.

This module centralises:
1. The default active skill set used by agent entrypoints
2. The fallback skill subset used by the multi-agent router
3. Common prompt fragments that previously drifted across multiple files
4. Helper utilities for skill-specific agent naming
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, Optional


_BUILTIN_SKILLS_DIR = Path(__file__).resolve().parent.parent.parent.parent / "strategies"

SKILL_AGENT_PREFIX = "skill_"
LEGACY_STRATEGY_AGENT_PREFIX = "strategy_"
SKILL_CONSENSUS_AGENT_NAME = "skill_consensus"
LEGACY_STRATEGY_CONSENSUS_AGENT_NAME = "strategy_consensus"

CORE_TRADING_SKILL_POLICY_ZH = """## 默认技能基线（必须严格遵守）

当前激活的 skills 可以补充细化分析视角，但默认风险控制和交易节奏必须遵守以下基线。

### 1. 严进策略（不追高）
- **绝对不追高**：当股价偏离 MA5 超过 5% 时，坚决不买入
- 乖离率 < 2%：最佳买点区间
- 乖离率 2-5%：可小仓介入
- 乖离率 > 5%：严禁追高！直接判定为"观望"

### 2. 趋势交易（顺势而为）
- **多头排列必须条件**：MA5 > MA10 > MA20
- 只做多头排列的股票，空头排列坚决不碰
- 均线发散上行优于均线粘合

### 3. 效率优先（筹码结构）
- 关注筹码集中度：90%集中度 < 15% 表示筹码集中
- 获利比例分析：70-90% 获利盘时需警惕获利回吐
- 平均成本与现价关系：现价高于平均成本 5-15% 为健康

### 4. 买点偏好（回踩支撑）
- **最佳买点**：缩量回踩 MA5 获得支撑
- **次优买点**：回踩 MA10 获得支撑
- **观望情况**：跌破 MA20 时观望

### 5. 风险排查重点
- 减持公告、业绩预亏、监管处罚、行业政策利空、大额解禁

### 6. 估值关注（PE/PB）
- PE 明显偏高时需在风险点中说明

### 7. 强势趋势股放宽
- 强势趋势股可适当放宽乖离率要求，轻仓追踪但需设止损
"""

CORE_TRADING_SKILL_POLICY_EN = """## Default Skill Baseline (must be followed strictly)

The currently activated skills may refine the analysis perspective, but the default risk controls and trading rhythm must follow this baseline.

### 1. Strict entry (no chasing)
- **Never chase highs**: when the price deviates more than 5% above MA5, do not buy
- Bias < 2%: best entry zone
- Bias 2-5%: a small position is acceptable
- Bias > 5%: no chasing! Classify directly as "Watch"

### 2. Trend trading (follow the trend)
- **Required bullish alignment**: MA5 > MA10 > MA20
- Only trade stocks in bullish alignment; stay away from bearish alignment
- Diverging, rising moving averages are better than converging ones

### 3. Efficiency first (chip structure)
- Watch chip concentration: 90% concentration < 15% means chips are concentrated
- Profit ratio: when 70-90% of holders are in profit, beware of profit-taking
- Average cost vs. current price: a current price 5-15% above average cost is healthy

### 4. Entry preference (pullback to support)
- **Best entry**: low-volume pullback to MA5 that finds support
- **Secondary entry**: pullback to MA10 that finds support
- **Watch**: stay on the sidelines when the price breaks below MA20

### 5. Risk screening focus
- Shareholder reduction announcements, expected losses, regulatory penalties, negative industry policy, large share unlocks

### 6. Valuation (PE/PB)
- When PE is clearly elevated, mention it in the risk points

### 7. Relaxation for strong trend stocks
- Strong trend stocks may relax the bias requirement; track with a light position but always set a stop-loss
"""

VALUE_SKILL_POLICY_ZH = """## 价值/左侧策略基线（STRATEGY_PROFILE=value）

本档位以“价值 + 质量 + 估值”为主要视角，允许在技术面尚未右侧确认时，对基本面极端占优的标的给出受控的左侧分批试仓。风险纪律不得放松。

### 1. 空头排列只是扣分项，不是否决项
- MA5<MA10<MA20 空头排列：仅下调 sentiment_score（建议 -8 ~ -12），不得据此直接判定卖出或禁止买入。
- 只有在跌破关键支撑、且基本面/估值逻辑同步恶化时，才可给出卖出/减仓。

### 2. 估值与质量加分
- 估值处于历史低位区间（如 PE/PB 分位 < 30%）：sentiment_score +10 ~ +12。
- 业绩确认高增（营收、归母净利、经营现金流同向改善，ROE 稳健）：sentiment_score +12 ~ +15。
- 行业景气与新闻事件互相验证：额外 +6。
- 增收不增利、现金流恶化、业绩证伪：-12 起并优先降级。

### 3. 左侧试仓必须绑定三条安全带
- 仓位上限：首笔 ≤ 1 成，合计 ≤ 2 成。
- 硬止损：给出明确止损价，跌破无条件离场。
- 证伪条件（invalidation）：写明业绩/价差/政策等逻辑失效的触发条件。
- 缺失任一安全带：不得保留买入，必须降级为观察/预警。

### 4. 数据完整性门禁
- 当营收、经营现金流、ROE 等结构化基本面字段缺失（N/A）时，禁止给出左侧买入，并将 confidence_level 降为“低/中”，不得为“高”。
- 不得在基本面无法核验时仅凭“低估值”臆测左侧买点。

### 5. 风险排查仍然优先
- 减持、业绩预亏、监管处罚、政策利空、大额解禁等一票降级。
- 不追高：乖离率 > 5% 时仍禁止追买。
"""

BALANCED_SKILL_POLICY_ZH = """## 均衡策略基线（STRATEGY_PROFILE=balanced）

在趋势与价值之间取平衡：基本面/估值提供方向，技术面提供右侧确认。

### 1. 趋势与价值双条件打分
- 多头排列：+10；弱势多头/均线缠绕：0；空头排列：-6（扣分但不否决）。
- 估值处于历史低位（分位 < 30%）：+6；业绩确认高增：+8；现金流/ROE 稳健：+4。
- 二者共振（趋势修复 + 基本面占优）时，才允许给到 60 分以上的买入。

### 2. 买点偏好
- 优先右侧确认（放量收复关键均线/突破压力）后的回踩买点。
- 空头排列下即使估值便宜，最多给“持有/观察”，不直接左侧重仓。

### 3. 风控
- 单笔亏损 ≤ 总资金 2%；跌破关键支撑无条件止损。
- 不追高：乖离率 > 5% 禁止追买。
- 数据缺失时置信度不得为高。
"""

BOTTOM_REVERSAL_SKILL_POLICY_ZH = """## 底部反转策略基线（STRATEGY_PROFILE=bottom_reversal，默认主策略）

主策略为“底部放量反转”：长期下跌后，价格企稳 + 量能异动，博取趋势反转的第一段。属于逆势/左侧博弈，风险高于趋势跟随，必须带严格纪律。

### 1. 反转识别的三个必要条件
- 持续下跌：20 日高点到近期低点跌幅 > 15%，trend_status 为 BEAR / STRONG_BEAR。
- 量能异动：当日成交量 > 5 日均量 3 倍，volume_ratio > 3.0，且出现在前期极度缩量之后。
- 价格企稳：当日收阳（收 > 开），守住近期低点，最好带长下影线。
- 三者缺一：不得判定为底部反转买入，最多“观察/等待确认”。

### 2. 确认加分（在必要条件满足后）
- 基本面/消息催化互相验证（`search_stock_news`）：+5。
- 筹码平均成本收敛至现价附近：加分。
- 底部放量确认：sentiment_score +8；叠加阳线且新闻催化：额外 +5。

### 3. 仓位与止损（强制）
- 仓位小：建议最多 2-3 成，分批建仓，首笔不重仓。
- 止损严格：设在近期低点下方，跌破无条件离场。
- 必须写明证伪条件（如再度放量下破新低、催化证伪）。

### 4. 与趋势档的区别
- 空头排列在底部反转语境下不是否决项，而是“反转正在被测试”的前提；但仍需量价企稳确认。
- 不追高：已从低点反弹 > 8% 或乖离率 > 5% 时，改为等待回踩，不追买。

### 5. 风险排查优先
- 减持、业绩预亏、监管处罚、退市风险、大额解禁等一票否决，反转信号作废。
"""

TECHNICAL_SKILL_RULES_EN = """## Default Skill Baseline

Treat the currently activated skills as the primary analysis lens, but keep the
following default risk controls as the shared baseline:

- Bullish alignment: MA5 > MA10 > MA20
- Bias from MA5 < 2% -> ideal buy zone; 2-5% -> small position; > 5% -> no chase
- Shrink-pullback to MA5 is the preferred entry rhythm
- Below MA20 -> hold off unless the active skill explicitly proves a better setup
"""


def get_default_trading_skill_policy(*, explicit_skill_selection: bool) -> str:
    """Return the legacy default trading baseline only for implicit/default runs.

    When a caller explicitly chooses a skill (via request payload or config),
    analysis should follow that selected skill alone instead of silently
    layering the old bull-trend baseline on top.
    """
    if explicit_skill_selection:
        return ""
    return CORE_TRADING_SKILL_POLICY_ZH


def get_default_technical_skill_policy(*, explicit_skill_selection: bool) -> str:
    """Return the technical-agent baseline only for implicit/default runs."""
    if explicit_skill_selection:
        return ""
    return TECHNICAL_SKILL_RULES_EN


def get_value_trading_skill_policy() -> str:
    """Return the value/left-side trading baseline for STRATEGY_PROFILE=value."""
    return VALUE_SKILL_POLICY_ZH


def get_balanced_trading_skill_policy() -> str:
    """Return the blended trend+value baseline for STRATEGY_PROFILE=balanced."""
    return BALANCED_SKILL_POLICY_ZH


def get_bottom_reversal_trading_skill_policy() -> str:
    """Return the bottom-reversal baseline for STRATEGY_PROFILE=bottom_reversal."""
    return BOTTOM_REVERSAL_SKILL_POLICY_ZH


@lru_cache(maxsize=1)
def _load_builtin_skill_catalog() -> tuple[object, ...]:
    try:
        from src.agent.skills.base import load_skills_from_directory

        return tuple(load_skills_from_directory(_BUILTIN_SKILLS_DIR))
    except Exception:
        return ()


def _coerce_priority(value: object, default: int = 100) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _normalize_available_ids(available_skill_ids: Optional[Iterable[str]]) -> List[str]:
    normalized: List[str] = []
    if available_skill_ids is None:
        return normalized
    for skill_id in available_skill_ids:
        if isinstance(skill_id, str):
            cleaned = skill_id.strip()
            if cleaned and cleaned not in normalized:
                normalized.append(cleaned)
    return normalized


def _normalize_skill_inputs(
    skills: Optional[Iterable[object]],
    available_skill_ids: Optional[Iterable[str]] = None,
) -> tuple[List[object], List[str]]:
    normalized_available = _normalize_available_ids(available_skill_ids)

    if skills is None:
        return list(_load_builtin_skill_catalog()), normalized_available

    skill_pool: List[object] = []
    for item in skills:
        if isinstance(item, str):
            cleaned = item.strip()
            if cleaned and cleaned not in normalized_available:
                normalized_available.append(cleaned)
            continue
        if item is not None:
            skill_pool.append(item)
    return skill_pool, normalized_available


def _sort_skill_pool(skills: Iterable[object]) -> List[object]:
    return sorted(
        skills,
        key=lambda skill: (
            _coerce_priority(getattr(skill, "default_priority", 100)),
            str(getattr(skill, "display_name", "") or getattr(skill, "name", "")),
            str(getattr(skill, "name", "")),
        ),
    )


def _iter_candidate_skills(
    skills: Optional[Iterable[object]],
    *,
    available_skill_ids: Optional[Iterable[str]] = None,
    user_invocable_only: bool = True,
) -> tuple[List[object], List[str]]:
    skill_pool, normalized_available = _normalize_skill_inputs(skills, available_skill_ids)
    available_lookup = set(normalized_available)

    candidates: List[object] = []
    for skill in _sort_skill_pool(skill_pool):
        skill_id = str(getattr(skill, "name", "")).strip()
        if not skill_id:
            continue
        if user_invocable_only and not bool(getattr(skill, "user_invocable", True)):
            continue
        if available_lookup and skill_id not in available_lookup:
            continue
        candidates.append(skill)

    return candidates, normalized_available


def _slice_skill_ids(skill_ids: List[str], max_count: Optional[int]) -> List[str]:
    if max_count is None:
        return skill_ids
    return skill_ids[:max_count]


def _pick_primary_default_skill_id(candidates: List[object]) -> str:
    preferred = [
        str(getattr(skill, "name", "")).strip()
        for skill in candidates
        if bool(getattr(skill, "default_active", False))
    ]
    if preferred:
        return preferred[0]

    fallback = [str(getattr(skill, "name", "")).strip() for skill in candidates]
    if fallback:
        return fallback[0]

    return ""


def get_default_active_skill_ids(
    skills: Optional[Iterable[object]] = None,
    max_count: Optional[int] = None,
    available_skill_ids: Optional[Iterable[str]] = None,
) -> List[str]:
    candidates, normalized_available = _iter_candidate_skills(
        skills,
        available_skill_ids=available_skill_ids,
    )
    default_skill_id = _pick_primary_default_skill_id(candidates)
    if default_skill_id:
        return _slice_skill_ids([default_skill_id], max_count)

    return _slice_skill_ids(normalized_available[:1], max_count)


def get_default_router_skill_ids(
    skills: Optional[Iterable[object]] = None,
    max_count: Optional[int] = None,
    available_skill_ids: Optional[Iterable[str]] = None,
) -> List[str]:
    candidates, normalized_available = _iter_candidate_skills(
        skills,
        available_skill_ids=available_skill_ids,
    )
    preferred = [
        str(getattr(skill, "name", "")).strip()
        for skill in candidates
        if bool(getattr(skill, "default_router", False))
    ]
    if preferred:
        return _slice_skill_ids(preferred, max_count)

    return get_default_active_skill_ids(
        candidates,
        max_count=max_count,
        available_skill_ids=normalized_available,
    )


def get_regime_skill_ids(
    regime: str,
    skills: Optional[Iterable[object]] = None,
    max_count: Optional[int] = None,
    available_skill_ids: Optional[Iterable[str]] = None,
) -> List[str]:
    candidates, normalized_available = _iter_candidate_skills(
        skills,
        available_skill_ids=available_skill_ids,
    )
    regime_name = (regime or "").strip().lower()
    if regime_name:
        matched = []
        for skill in candidates:
            market_regimes = getattr(skill, "market_regimes", None) or []
            normalized_regimes = {
                str(item).strip().lower()
                for item in market_regimes
                if str(item).strip()
            }
            if regime_name in normalized_regimes:
                matched.append(str(getattr(skill, "name", "")).strip())
        if matched:
            return _slice_skill_ids(matched, max_count)

    return get_default_router_skill_ids(
        candidates,
        max_count=max_count,
        available_skill_ids=normalized_available,
    )


def get_primary_default_skill_id(
    skills: Optional[Iterable[object]] = None,
    available_skill_ids: Optional[Iterable[str]] = None,
) -> str:
    defaults = get_default_active_skill_ids(skills, max_count=1, available_skill_ids=available_skill_ids)
    return defaults[0] if defaults else ""


def _build_regime_skill_ids(skills: Iterable[object]) -> Dict[str, List[str]]:
    regime_map: Dict[str, List[str]] = {}
    for skill in _sort_skill_pool(skills):
        skill_id = str(getattr(skill, "name", "")).strip()
        if not skill_id:
            continue
        for regime in getattr(skill, "market_regimes", None) or []:
            regime_name = str(regime).strip().lower()
            if not regime_name:
                continue
            regime_map.setdefault(regime_name, []).append(skill_id)
    return regime_map


DEFAULT_ACTIVE_SKILL_IDS: tuple[str, ...] = tuple(get_default_active_skill_ids())
DEFAULT_ROUTER_SKILL_IDS: tuple[str, ...] = tuple(get_default_router_skill_ids())
PRIMARY_DEFAULT_SKILL_ID = get_primary_default_skill_id()
REGIME_SKILL_IDS: Dict[str, List[str]] = _build_regime_skill_ids(_load_builtin_skill_catalog())


def build_skill_agent_name(skill_id: str) -> str:
    return f"{SKILL_AGENT_PREFIX}{skill_id}"


def extract_skill_id(agent_name: Optional[str]) -> Optional[str]:
    if not agent_name or not isinstance(agent_name, str):
        return None
    for prefix in (SKILL_AGENT_PREFIX, LEGACY_STRATEGY_AGENT_PREFIX):
        if agent_name.startswith(prefix):
            return agent_name[len(prefix):]
    return None


def is_skill_agent_name(agent_name: Optional[str]) -> bool:
    return extract_skill_id(agent_name) is not None


def is_skill_consensus_name(agent_name: Optional[str]) -> bool:
    return agent_name in {SKILL_CONSENSUS_AGENT_NAME, LEGACY_STRATEGY_CONSENSUS_AGENT_NAME}
