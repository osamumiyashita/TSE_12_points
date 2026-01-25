"""
TSE 12因子 Factor Manager - AI Agent & Database Integration

This module provides:
1. Pure functions for TSE 12 factor evaluation
2. Database operations (PostgreSQL/DuckDB)
3. AI agent integration hooks
4. Memory/state management

@version 1.0.0
@date 2026-01-26
"""

import json
import uuid
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple
from pathlib import Path

# ============================================================================
# DATA CLASSES (Immutable structures)
# ============================================================================

@dataclass(frozen=True)
class Criterion:
    """Single evaluation criterion"""
    id: str
    label: str
    label_en: str
    max_points: int

@dataclass(frozen=True)
class FactorDefinition:
    """TSE Factor definition"""
    id: int
    name: str
    name_en: str
    phase: str
    yoshida_function: str
    format_criteria: Tuple[Criterion, ...]
    quality_criteria: Tuple[Criterion, ...]

@dataclass
class EvaluationResult:
    """Evaluation result for a factor"""
    factor_id: int
    company_code: str
    evaluation_date: str
    uuid: str
    format_checks: Dict[str, bool]
    quality_checks: Dict[str, bool]
    format_score: int
    quality_score: int
    total_score: int
    max_score: int
    comments: Dict[str, str]
    improvements: List[Dict]

# ============================================================================
# FACTOR 1 DEFINITION
# ============================================================================

FACTOR_1 = FactorDefinition(
    id=1,
    name="資本コストを投資家視点で捉える",
    name_en="Capture capital cost from investor perspective",
    phase="Phase I",
    yoshida_function="構成機能",
    format_criteria=(
        Criterion("F1-1", "株主資本コスト（CoE）の数値が開示", "CoE disclosure", 2),
        Criterion("F1-2", "WACC（加重平均資本コスト）が開示", "WACC disclosure", 2),
        Criterion("F1-3", "資本コスト算出方法（CAPM等）が記載", "Calculation method", 1),
    ),
    quality_criteria=(
        Criterion("Q1-1", "投資家視点での妥当性検証がある", "Investor validation", 2),
        Criterion("Q1-2", "業界・同業他社との比較がある", "Peer comparison", 1),
        Criterion("Q1-3", "経年変化の分析がある", "Historical analysis", 1),
        Criterion("Q1-4", "今後の見通し・目標が示されている", "Future outlook", 1),
    ),
)

# ============================================================================
# FACTOR 2 DEFINITION
# ============================================================================

FACTOR_2 = FactorDefinition(
    id=2,
    name="多面的に分析・評価する",
    name_en="Multidimensional analysis and evaluation",
    phase="Phase I",
    yoshida_function="構成機能",
    format_criteria=(
        Criterion("F2-1", "ROE/ROIC分解（DuPont分析）を開示", "DuPont analysis", 2),
        Criterion("F2-2", "セグメント別ROIC/収益性分析を開示", "Segment ROIC", 2),
        Criterion("F2-3", "時系列推移（3年以上）を開示", "Time series", 1),
    ),
    quality_criteria=(
        Criterion("Q2-1", "価値創造額（投下資本×WACC×(ROIC/WACC-1)）を算出", "Value Creation calculation", 2),
        Criterion("Q2-2", "同業他社との比較分析がある", "Peer comparison", 1),
        Criterion("Q2-3", "経営者目線での分解式を活用", "Manager view formula", 1),
        Criterion("Q2-4", "GCC9BOX等のフレームワークとの連携", "GCC9BOX integration", 1),
    ),
)

# ============================================================================
# VALUE CREATION FORMULAS
# ============================================================================

VALUE_CREATION_FORMULAS = {
    "investor": {
        "name": "投資家目線",
        "formula": "価値創造額 = 投下資本 × WACC × (ROIC/WACC - 1)",
        "rectangle": {
            "height": "WACC × (ROIC/WACC - 1)",
            "width": "投下資本",
            "area": "価値創造額"
        }
    },
    "manager": {
        "name": "経営者目線",
        "formula": "価値創造額 = 売上高 × (NOPATマージン - WACC × 投下資本売上高比)",
        "rectangle": {
            "height": "NOPATマージン - WACC × 投下資本売上高比",
            "width": "売上高",
            "area": "価値創造額"
        }
    },
}

# ============================================================================
# PURE FUNCTIONS
# ============================================================================

def calculate_format_score(factor: FactorDefinition, checks: Dict[str, bool]) -> int:
    """Pure function: Calculate format score from checks"""
    return sum(
        c.max_points for c in factor.format_criteria
        if checks.get(c.id, False)
    )

def calculate_quality_score(factor: FactorDefinition, checks: Dict[str, bool]) -> int:
    """Pure function: Calculate quality score from checks"""
    return sum(
        c.max_points for c in factor.quality_criteria
        if checks.get(c.id, False)
    )

def calculate_total(factor: FactorDefinition, format_checks: Dict[str, bool], quality_checks: Dict[str, bool]) -> Tuple[int, int, int, int]:
    """Pure function: Calculate all scores"""
    format_score = calculate_format_score(factor, format_checks)
    quality_score = calculate_quality_score(factor, quality_checks)
    max_format = sum(c.max_points for c in factor.format_criteria)
    max_quality = sum(c.max_points for c in factor.quality_criteria)
    return format_score, quality_score, format_score + quality_score, max_format + max_quality

def get_rating(percentage: float) -> Dict:
    """Pure function: Get rating based on percentage"""
    if percentage >= 80:
        return {"level": "優秀", "level_en": "Excellent", "stars": 5, "color": "#38a169"}
    if percentage >= 60:
        return {"level": "良好", "level_en": "Good", "stars": 4, "color": "#3182ce"}
    if percentage >= 40:
        return {"level": "普通", "level_en": "Average", "stars": 3, "color": "#d69e2e"}
    if percentage >= 20:
        return {"level": "要改善", "level_en": "Below Average", "stars": 2, "color": "#dd6b20"}
    return {"level": "不十分", "level_en": "Poor", "stars": 1, "color": "#e53e3e"}

def generate_improvements(factor: FactorDefinition, format_checks: Dict[str, bool], quality_checks: Dict[str, bool]) -> List[Dict]:
    """Pure function: Generate improvement recommendations"""
    improvements = []

    # Stakeholder mapping for Factor 1 and Factor 2
    stakeholder_map = {
        # Factor 1
        "F1-1": ("市川CFO", "high"),
        "F1-2": ("市川CFO", "high"),
        "F1-3": ("市川CFO", "medium"),
        "Q1-1": ("JPR + 市川CFO", "high"),
        "Q1-2": ("JPR", "medium"),
        "Q1-3": ("市川CFO", "low"),
        "Q1-4": ("市川CFO", "medium"),
        # Factor 2
        "F2-1": ("市川CFO", "high"),
        "F2-2": ("市川CFO", "high"),
        "F2-3": ("CFO部下", "medium"),
        "Q2-1": ("JPR + 市川CFO", "high"),
        "Q2-2": ("JPR", "medium"),
        "Q2-3": ("JPR + 市川CFO", "medium"),
        "Q2-4": ("JPR", "low"),
    }

    for c in factor.format_criteria:
        if not format_checks.get(c.id, False):
            stakeholder, priority = stakeholder_map.get(c.id, ("未定", "medium"))
            improvements.append({
                "criterion_id": c.id,
                "criterion": c.label,
                "priority": priority,
                "stakeholder": stakeholder,
                "yoshida_phase": "遂行機能",
            })

    for c in factor.quality_criteria:
        if not quality_checks.get(c.id, False):
            stakeholder, priority = stakeholder_map.get(c.id, ("未定", "medium"))
            improvements.append({
                "criterion_id": c.id,
                "criterion": c.label,
                "priority": priority,
                "stakeholder": stakeholder,
                "yoshida_phase": "循環機能",
            })

    return sorted(improvements, key=lambda x: {"high": 0, "medium": 1, "low": 2}[x["priority"]])


# ============================================================================
# 価値創造額 CALCULATION FUNCTIONS (Pure)
# ============================================================================

def calculate_value_creation_investor(invested_capital: float, roic: float, wacc: float) -> Dict:
    """
    Calculate 価値創造額 from Investor perspective (Pure function)
    価値創造額 = 投下資本 × WACC × (ROIC/WACC - 1)

    Args:
        invested_capital: 投下資本 (million yen)
        roic: ROIC as decimal (e.g., 0.08 for 8%)
        wacc: WACC as decimal (e.g., 0.05 for 5%)

    Returns:
        Dict with value_creation, roic_wacc_ratio, is_value_creating
    """
    roic_wacc_ratio = roic / wacc if wacc > 0 else 0
    spread_factor = roic_wacc_ratio - 1
    value_creation = invested_capital * wacc * spread_factor

    return {
        "value_creation": value_creation,
        "spread_factor": spread_factor,
        "spread_factor_percent": spread_factor * 100,
        "roic_wacc_ratio": roic_wacc_ratio,
        "is_value_creating": spread_factor > 0,
        "height": wacc * spread_factor * 100,  # 高さ = WACC × (ROIC/WACC - 1) in %
        "width": invested_capital,  # 横幅 = 投下資本
        "formula": f"価値創造額 = {invested_capital:,.0f} × {wacc*100:.1f}% × ({roic_wacc_ratio:.2f} - 1) = {value_creation:,.0f}"
    }


def calculate_value_creation_manager(revenue: float, nopat_margin: float, wacc: float, ic_to_revenue: float) -> Dict:
    """
    Calculate 価値創造額 from Manager perspective (Pure function)
    価値創造額 = 売上高 × (NOPATマージン - WACC × 投下資本売上高比)

    Args:
        revenue: 売上高 (million yen)
        nopat_margin: NOPATマージン as decimal
        wacc: WACC as decimal
        ic_to_revenue: 投下資本売上高比 as decimal

    Returns:
        Dict with value_creation, spread_margin, is_value_creating
    """
    wacc_ic_rev = wacc * ic_to_revenue
    spread_margin = nopat_margin - wacc_ic_rev
    value_creation = revenue * spread_margin

    return {
        "value_creation": value_creation,
        "spread_margin": spread_margin,
        "spread_margin_percent": spread_margin * 100,
        "wacc_ic_rev": wacc_ic_rev,
        "wacc_ic_rev_percent": wacc_ic_rev * 100,
        "is_value_creating": spread_margin > 0,
        "height": spread_margin * 100,  # 高さ = スプレッドマージン in %
        "width": revenue,  # 横幅 = 売上高
        "formula": f"価値創造額 = {revenue:,.0f} × ({nopat_margin*100:.1f}% - {wacc*100:.1f}% × {ic_to_revenue:.2f}) = {value_creation:,.0f}"
    }


def decompose_roic(nopat: float, revenue: float, invested_capital: float) -> Dict:
    """
    ROIC Tree Decomposition (Pure function)
    ROIC = NOPAT/投下資本 = (NOPAT/売上高) × (売上高/投下資本)

    Returns:
        Dict with roic, nopat_margin, ic_turnover
    """
    roic = nopat / invested_capital if invested_capital > 0 else 0
    nopat_margin = nopat / revenue if revenue > 0 else 0
    ic_turnover = revenue / invested_capital if invested_capital > 0 else 0

    return {
        "roic": roic,
        "roic_percent": roic * 100,
        "nopat_margin": nopat_margin,
        "nopat_margin_percent": nopat_margin * 100,
        "ic_turnover": ic_turnover,
        "verification": abs(roic - (nopat_margin * ic_turnover)) < 0.0001
    }

# ============================================================================
# EVALUATION FUNCTIONS
# ============================================================================

def evaluate_factor_1(company_code: str, format_checks: Dict[str, bool], quality_checks: Dict[str, bool], comments: Optional[Dict[str, str]] = None) -> EvaluationResult:
    """Create complete evaluation result for Factor 1"""
    format_score, quality_score, total, max_score = calculate_total(FACTOR_1, format_checks, quality_checks)

    return EvaluationResult(
        factor_id=1,
        company_code=company_code,
        evaluation_date=datetime.now().strftime("%Y-%m-%d"),
        uuid=f"{company_code}-F01-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8]}",
        format_checks=format_checks,
        quality_checks=quality_checks,
        format_score=format_score,
        quality_score=quality_score,
        total_score=total,
        max_score=max_score,
        comments=comments or {},
        improvements=generate_improvements(FACTOR_1, format_checks, quality_checks),
    )


def evaluate_factor_2(company_code: str, format_checks: Dict[str, bool], quality_checks: Dict[str, bool], comments: Optional[Dict[str, str]] = None, financials: Optional[Dict] = None) -> EvaluationResult:
    """Create complete evaluation result for Factor 2 (Multi-dimensional Analysis)"""
    format_score, quality_score, total, max_score = calculate_total(FACTOR_2, format_checks, quality_checks)

    # Calculate 価値創造額 if financials provided
    value_creation_result = None
    if financials:
        value_creation_result = calculate_value_creation_investor(
            financials.get("invested_capital", 0),
            financials.get("roic", 0),
            financials.get("wacc", 0)
        )

    enhanced_comments = comments or {}
    if value_creation_result:
        enhanced_comments["value_creation_formula"] = value_creation_result["formula"]
        enhanced_comments["is_value_creating"] = str(value_creation_result["is_value_creating"])

    return EvaluationResult(
        factor_id=2,
        company_code=company_code,
        evaluation_date=datetime.now().strftime("%Y-%m-%d"),
        uuid=f"{company_code}-F02-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8]}",
        format_checks=format_checks,
        quality_checks=quality_checks,
        format_score=format_score,
        quality_score=quality_score,
        total_score=total,
        max_score=max_score,
        comments=enhanced_comments,
        improvements=generate_improvements(FACTOR_2, format_checks, quality_checks),
    )

# ============================================================================
# DATABASE OPERATIONS (PostgreSQL/DuckDB)
# ============================================================================

class EvaluationDB:
    """Database operations for evaluations"""

    def __init__(self, db_type: str = "json", connection_string: str = None):
        self.db_type = db_type
        self.connection_string = connection_string
        self.data_dir = Path(__file__).parent.parent / "data"
        self.data_dir.mkdir(exist_ok=True)

    def save_evaluation(self, result: EvaluationResult) -> str:
        """Save evaluation to database/file"""
        if self.db_type == "json":
            return self._save_json(result)
        elif self.db_type == "postgres":
            return self._save_postgres(result)
        elif self.db_type == "duckdb":
            return self._save_duckdb(result)
        else:
            raise ValueError(f"Unknown db_type: {self.db_type}")

    def _save_json(self, result: EvaluationResult) -> str:
        """Save to JSON file"""
        filepath = self.data_dir / f"{result.company_code}_factor{result.factor_id}_{result.evaluation_date}.json"
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(asdict(result), f, ensure_ascii=False, indent=2)
        return str(filepath)

    def _save_postgres(self, result: EvaluationResult) -> str:
        """Save to PostgreSQL (placeholder)"""
        # TODO: Implement PostgreSQL integration
        # import psycopg2
        # conn = psycopg2.connect(self.connection_string)
        # ...
        return "postgres://saved"

    def _save_duckdb(self, result: EvaluationResult) -> str:
        """Save to DuckDB (placeholder)"""
        # TODO: Implement DuckDB integration
        # import duckdb
        # conn = duckdb.connect(self.connection_string)
        # ...
        return "duckdb://saved"

    def load_evaluation(self, company_code: str, factor_id: int, date: str = None) -> Optional[EvaluationResult]:
        """Load evaluation from database/file"""
        if self.db_type == "json":
            return self._load_json(company_code, factor_id, date)
        return None

    def _load_json(self, company_code: str, factor_id: int, date: str = None) -> Optional[EvaluationResult]:
        """Load from JSON file"""
        pattern = f"{company_code}_factor{factor_id}_*.json"
        files = sorted(self.data_dir.glob(pattern), reverse=True)

        if not files:
            return None

        # Get latest or specific date
        target_file = None
        if date:
            for f in files:
                if date in f.name:
                    target_file = f
                    break
        else:
            target_file = files[0]  # Latest

        if not target_file:
            return None

        with open(target_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return EvaluationResult(**data)

    def get_history(self, company_code: str, factor_id: int, limit: int = 10) -> List[Dict]:
        """Get evaluation history"""
        if self.db_type == "json":
            pattern = f"{company_code}_factor{factor_id}_*.json"
            files = sorted(self.data_dir.glob(pattern), reverse=True)[:limit]
            history = []
            for f in files:
                with open(f, "r", encoding="utf-8") as file:
                    data = json.load(file)
                    history.append({
                        "date": data["evaluation_date"],
                        "format_score": data["format_score"],
                        "quality_score": data["quality_score"],
                        "total_score": data["total_score"],
                    })
            return history
        return []

# ============================================================================
# AI AGENT INTEGRATION
# ============================================================================

def get_factor_by_id(factor_id: int) -> Optional[FactorDefinition]:
    """Get factor definition by ID"""
    factors = {1: FACTOR_1, 2: FACTOR_2}
    return factors.get(factor_id)


def prepare_agent_context(result: EvaluationResult) -> str:
    """Prepare context for Claude agent"""
    factor = get_factor_by_id(result.factor_id)
    if not factor:
        return f"Unknown factor: {result.factor_id}"

    return f"""
## TSE Factor {result.factor_id} Evaluation Context

### Factor: {factor.name} ({factor.name_en})
### Company: {result.company_code}
### Date: {result.evaluation_date}
### UUID: {result.uuid}

### Yoshida Theory Phase: {factor.yoshida_function}

### Scores:
- Format: {result.format_score}/{sum(c.max_points for c in factor.format_criteria)}
- Quality: {result.quality_score}/{sum(c.max_points for c in factor.quality_criteria)}
- Total: {result.total_score}/{result.max_score}

### Missing Items:
{chr(10).join(f"- {imp['criterion_id']}: {imp['criterion']} (Priority: {imp['priority']}, Stakeholder: {imp['stakeholder']})" for imp in result.improvements)}

### Comments:
{chr(10).join(f"- {k}: {v}" for k, v in result.comments.items()) if result.comments else "None"}

### Action Required:
Please analyze this evaluation and provide specific recommendations for improvement.
"""

# ============================================================================
# CLI INTERFACE
# ============================================================================

def main():
    """CLI entry point - demonstrates both Factor 1 and Factor 2 evaluations"""

    db = EvaluationDB(db_type="json")

    # ========== Factor 1 Evaluation ==========
    print("=" * 60)
    print("TSE Factor 1: 資本コストを投資家視点で捉える")
    print("=" * 60)

    f1_format_checks = {"F1-1": False, "F1-2": False, "F1-3": False}
    f1_quality_checks = {"Q1-1": False, "Q1-2": False, "Q1-3": False, "Q1-4": False}

    result1 = evaluate_factor_1(
        company_code="9252",
        format_checks=f1_format_checks,
        quality_checks=f1_quality_checks,
        comments={
            "current": "資本コストに関する開示なし",
            "gap": "TSE要請の基本項目が欠如",
            "recommendation": "次回決算から開示開始",
        }
    )

    filepath1 = db.save_evaluation(result1)
    print(f"Company: {result1.company_code}")
    print(f"UUID: {result1.uuid}")
    print(f"Score: {result1.total_score}/{result1.max_score}")
    print(f"Saved to: {filepath1}")

    # ========== Factor 2 Evaluation ==========
    print("\n" + "=" * 60)
    print("TSE Factor 2: 多面的に分析・評価する")
    print("=" * 60)

    f2_format_checks = {"F2-1": False, "F2-2": False, "F2-3": False}
    f2_quality_checks = {"Q2-1": False, "Q2-2": False, "Q2-3": False, "Q2-4": False}

    # Financial data for EVA calculation
    financials = {
        "invested_capital": 5000,  # 百万円
        "roic": 0.05,  # 5%
        "wacc": 0.07,  # 7%
    }

    result2 = evaluate_factor_2(
        company_code="9252",
        format_checks=f2_format_checks,
        quality_checks=f2_quality_checks,
        comments={
            "current": "ROIC分解・セグメント分析の開示なし",
            "gap": "多面的分析の欠如",
            "recommendation": "DuPont分析とセグメントROICの導入",
        },
        financials=financials
    )

    filepath2 = db.save_evaluation(result2)
    print(f"Company: {result2.company_code}")
    print(f"UUID: {result2.uuid}")
    print(f"Score: {result2.total_score}/{result2.max_score}")
    print(f"Saved to: {filepath2}")

    # ========== 価値創造額 Calculation Demo ==========
    print("\n" + "=" * 60)
    print("価値創造額 Calculation Demo")
    print("=" * 60)

    vc_investor = calculate_value_creation_investor(5000, 0.05, 0.07)
    print(f"\n投資家目線 (Investor View):")
    print(f"  {vc_investor['formula']}")
    print(f"  ROIC/WACC Ratio: {vc_investor['roic_wacc_ratio']:.2f}")
    print(f"  高さ (Height): {vc_investor['height']:.1f}%")
    print(f"  横幅 (Width): {vc_investor['width']:,.0f}百万円")
    print(f"  価値創造: {vc_investor['is_value_creating']}")

    vc_manager = calculate_value_creation_manager(10000, 0.04, 0.07, 0.50)
    print(f"\n経営者目線 (Manager View):")
    print(f"  {vc_manager['formula']}")
    print(f"  高さ (Height): {vc_manager['height']:.1f}%")
    print(f"  横幅 (Width): {vc_manager['width']:,.0f}百万円")
    print(f"  価値創造: {vc_manager['is_value_creating']}")

    roic_decomp = decompose_roic(200, 5000, 4000)
    print(f"\nROIC分解 (ROIC Decomposition):")
    print(f"  ROIC: {roic_decomp['roic_percent']:.1f}%")
    print(f"  NOPATマージン: {roic_decomp['nopat_margin_percent']:.1f}%")
    print(f"  投下資本回転率: {roic_decomp['ic_turnover']:.2f}x")

    # ========== Improvements Summary ==========
    print("\n" + "=" * 60)
    print("Improvement Actions Summary")
    print("=" * 60)

    for result in [result1, result2]:
        print(f"\n因子{result.factor_id}:")
        for imp in result.improvements:
            print(f"  [{imp['priority'].upper()}] {imp['criterion']} → {imp['stakeholder']}")


if __name__ == "__main__":
    main()
