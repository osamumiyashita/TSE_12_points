/**
 * TSE 12因子 Pure Functions Module
 *
 * Pure functions for TSE "Capital Cost and Stock Price Conscious Management" 12 Factors
 * Each function has NO side effects - same input always produces same output
 *
 * @module tse-factors
 * @version 1.0.0
 * @date 2026-01-26
 */

// ============================================================================
// FACTOR DEFINITIONS (Immutable)
// ============================================================================

export const TSE_FACTORS = Object.freeze({
  PHASE_I: {
    name: 'Phase I: 現状分析・評価',
    nameEn: 'Current Analysis & Evaluation',
    yoshidaFunction: '構成機能', // Constitutive function
    factors: [
      { id: 1, name: '資本コストを投資家視点で捉える', nameEn: 'Capture capital cost from investor perspective', maxScore: 10 },
      { id: 2, name: '多面的に分析・評価する', nameEn: 'Multidimensional analysis and evaluation', maxScore: 10 },
      { id: 3, name: 'B/Sの効率性を点検する', nameEn: 'Review B/S efficiency', maxScore: 10 }
    ]
  },
  PHASE_II: {
    name: 'Phase II: 取組みの検討・開示',
    nameEn: 'Initiative Planning & Disclosure',
    yoshidaFunction: '遂行機能', // Performative function
    factors: [
      { id: 4, name: '目標を設定する', nameEn: 'Set targets', maxScore: 10 },
      { id: 5, name: '資本配分を意識した施策を実行', nameEn: 'Execute capital allocation initiatives', maxScore: 10 },
      { id: 6, name: '資本コスト低減を意識する', nameEn: 'Focus on capital cost reduction', maxScore: 10 },
      { id: 7, name: '役員報酬を設計する', nameEn: 'Design executive compensation', maxScore: 10 },
      { id: 8, name: '長期ビジョンと連動させる', nameEn: 'Link with long-term vision', maxScore: 10 }
    ]
  },
  PHASE_III: {
    name: 'Phase III: 株主・投資者との対話',
    nameEn: 'Shareholder & Investor Dialogue',
    yoshidaFunction: '循環機能', // Circulatory function (構成↔遂行)
    factors: [
      { id: 9, name: '経営陣・取締役会が関与する', nameEn: 'Management and board involvement', maxScore: 10 },
      { id: 10, name: '株主属性に応じたアプローチ', nameEn: 'Approach by shareholder attributes', maxScore: 10 },
      { id: 11, name: '対話状況を開示する', nameEn: 'Disclose dialogue status', maxScore: 10 },
      { id: 12, name: '継続的にブラッシュアップする', nameEn: 'Continuous improvement', maxScore: 10 }
    ]
  }
});

// ============================================================================
// FACTOR 1: 資本コストを投資家視点で捉える
// ============================================================================

/**
 * Factor 1 Evaluation Criteria (Immutable)
 */
export const FACTOR_1_CRITERIA = Object.freeze({
  format: [
    { id: 'F1-1', label: '株主資本コスト（CoE）の数値が開示', maxPoints: 2 },
    { id: 'F1-2', label: 'WACC（加重平均資本コスト）が開示', maxPoints: 2 },
    { id: 'F1-3', label: '資本コスト算出方法（CAPM等）が記載', maxPoints: 1 }
  ],
  quality: [
    { id: 'Q1-1', label: '投資家視点での妥当性検証がある', maxPoints: 2 },
    { id: 'Q1-2', label: '業界・同業他社との比較がある', maxPoints: 1 },
    { id: 'Q1-3', label: '経年変化の分析がある', maxPoints: 1 },
    { id: 'Q1-4', label: '今後の見通し・目標が示されている', maxPoints: 1 }
  ]
});

/**
 * Calculate Factor 1 format score
 * @param {Object} checks - { 'F1-1': boolean, 'F1-2': boolean, 'F1-3': boolean }
 * @returns {number} Format score
 */
export const calculateFactor1FormatScore = (checks) => {
  return FACTOR_1_CRITERIA.format.reduce((total, criterion) => {
    return total + (checks[criterion.id] ? criterion.maxPoints : 0);
  }, 0);
};

/**
 * Calculate Factor 1 quality score
 * @param {Object} checks - { 'Q1-1': boolean, ... }
 * @returns {number} Quality score
 */
export const calculateFactor1QualityScore = (checks) => {
  return FACTOR_1_CRITERIA.quality.reduce((total, criterion) => {
    return total + (checks[criterion.id] ? criterion.maxPoints : 0);
  }, 0);
};

/**
 * Calculate total Factor 1 score
 * @param {Object} formatChecks
 * @param {Object} qualityChecks
 * @returns {{ format: number, quality: number, total: number, maxScore: number }}
 */
export const calculateFactor1Total = (formatChecks, qualityChecks) => {
  const format = calculateFactor1FormatScore(formatChecks);
  const quality = calculateFactor1QualityScore(qualityChecks);
  const maxFormat = FACTOR_1_CRITERIA.format.reduce((t, c) => t + c.maxPoints, 0);
  const maxQuality = FACTOR_1_CRITERIA.quality.reduce((t, c) => t + c.maxPoints, 0);

  return Object.freeze({
    format,
    quality,
    total: format + quality,
    maxScore: maxFormat + maxQuality,
    maxFormat,
    maxQuality
  });
};

// ============================================================================
// GENERIC SCORING FUNCTIONS
// ============================================================================

/**
 * Calculate percentage (pure function)
 * @param {number} score
 * @param {number} maxScore
 * @returns {number} Percentage (0-100)
 */
export const calculatePercentage = (score, maxScore) =>
  maxScore > 0 ? Math.round((score / maxScore) * 100) : 0;

/**
 * Determine rating level based on percentage
 * @param {number} percentage
 * @returns {{ level: string, stars: number, color: string }}
 */
export const getRatingLevel = (percentage) => {
  if (percentage >= 80) return Object.freeze({ level: 'Excellent', levelJa: '優秀', stars: 5, color: '#38a169' });
  if (percentage >= 60) return Object.freeze({ level: 'Good', levelJa: '良好', stars: 4, color: '#3182ce' });
  if (percentage >= 40) return Object.freeze({ level: 'Average', levelJa: '普通', stars: 3, color: '#d69e2e' });
  if (percentage >= 20) return Object.freeze({ level: 'Below Average', levelJa: '要改善', stars: 2, color: '#dd6b20' });
  return Object.freeze({ level: 'Poor', levelJa: '不十分', stars: 1, color: '#e53e3e' });
};

/**
 * Generate star rating string
 * @param {number} stars - Number of filled stars (1-5)
 * @returns {string} Star string like "★★★☆☆"
 */
export const generateStarRating = (stars) =>
  '★'.repeat(Math.max(0, Math.min(5, stars))) + '☆'.repeat(Math.max(0, 5 - stars));

// ============================================================================
// FACTOR GAP ANALYSIS
// ============================================================================

/**
 * Calculate gap between current and target score
 * @param {number} current
 * @param {number} target
 * @returns {{ gap: number, percentageToTarget: number, status: string }}
 */
export const calculateGap = (current, target) => {
  const gap = target - current;
  const percentageToTarget = target > 0 ? Math.round((current / target) * 100) : 0;

  let status;
  if (percentageToTarget >= 100) status = 'achieved';
  else if (percentageToTarget >= 75) status = 'on-track';
  else if (percentageToTarget >= 50) status = 'needs-attention';
  else status = 'critical';

  return Object.freeze({ gap, percentageToTarget, status });
};

// ============================================================================
// IMPROVEMENT SUGGESTIONS (Pure function - returns based on missing items)
// ============================================================================

/**
 * Generate improvement suggestions for Factor 1
 * @param {Object} formatChecks
 * @param {Object} qualityChecks
 * @returns {Array<{ priority: string, item: string, suggestion: string, stakeholder: string }>}
 */
export const generateFactor1Improvements = (formatChecks, qualityChecks) => {
  const improvements = [];

  // Format improvements
  if (!formatChecks['F1-1']) {
    improvements.push({
      priority: 'high',
      item: 'F1-1',
      suggestion: '株主資本コスト（CoE）の数値を決算説明資料または統合報告書に開示',
      stakeholder: '市川CFO',
      yoshidaPhase: '遂行機能'
    });
  }
  if (!formatChecks['F1-2']) {
    improvements.push({
      priority: 'high',
      item: 'F1-2',
      suggestion: 'WACC（加重平均資本コスト）を算出し開示',
      stakeholder: '市川CFO',
      yoshidaPhase: '遂行機能'
    });
  }
  if (!formatChecks['F1-3']) {
    improvements.push({
      priority: 'medium',
      item: 'F1-3',
      suggestion: '資本コスト算出方法（CAPM、リスクフリーレート、β値等）を明記',
      stakeholder: '市川CFO',
      yoshidaPhase: '構成機能'
    });
  }

  // Quality improvements
  if (!qualityChecks['Q1-1']) {
    improvements.push({
      priority: 'high',
      item: 'Q1-1',
      suggestion: '投資家サーベイを実施し、投資家視点での資本コスト期待を検証',
      stakeholder: 'JPR + 市川CFO',
      yoshidaPhase: '循環機能'
    });
  }
  if (!qualityChecks['Q1-2']) {
    improvements.push({
      priority: 'medium',
      item: 'Q1-2',
      suggestion: '同業他社との資本コスト比較分析を実施',
      stakeholder: 'JPR',
      yoshidaPhase: '構成機能'
    });
  }

  return Object.freeze(improvements);
};

// ============================================================================
// FACTOR 2: 多面的に分析・評価する (Multidimensional Analysis)
// ============================================================================

/**
 * Factor 2 Evaluation Criteria (Immutable)
 * Focus: ROIC/ROE decomposition, segment analysis, time-series, peer comparison
 */
export const FACTOR_2_CRITERIA = Object.freeze({
  format: [
    { id: 'F2-1', label: 'ROE/ROIC分解（DuPont分析）を開示', maxPoints: 2 },
    { id: 'F2-2', label: 'セグメント別ROIC/収益性分析を開示', maxPoints: 2 },
    { id: 'F2-3', label: '時系列推移（3年以上）を開示', maxPoints: 1 }
  ],
  quality: [
    { id: 'Q2-1', label: '価値創造額（投下資本×WACC×(ROIC/WACC-1)）を算出', maxPoints: 2 },
    { id: 'Q2-2', label: '同業他社との比較分析がある', maxPoints: 1 },
    { id: 'Q2-3', label: '経営者目線での分解式を活用', maxPoints: 1 },
    { id: 'Q2-4', label: 'GCC9BOX等のフレームワークとの連携', maxPoints: 1 }
  ]
});

/**
 * 価値創造額 Formulas with Rectangle Visualization (Pure Constants)
 */
export const VALUE_CREATION_FORMULAS = Object.freeze({
  investor: {
    name: '投資家目線',
    formula: '価値創造額 = 投下資本 × WACC × (ROIC/WACC - 1)',
    rectangle: {
      height: 'WACC × (ROIC/WACC - 1)',
      width: '投下資本',
      area: '価値創造額'
    },
    components: ['投下資本', 'WACC', 'ROIC/WACC比率']
  },
  manager: {
    name: '経営者目線',
    formula: '価値創造額 = 売上高 × (NOPATマージン - WACC × 投下資本売上高比)',
    rectangle: {
      height: 'NOPATマージン - WACC × 投下資本売上高比',
      width: '売上高',
      area: '価値創造額'
    },
    components: ['売上高', 'NOPATマージン', 'WACC', '投下資本売上高比']
  },
  roicTree: {
    name: 'ROICツリー分解',
    branches: [
      { level: 0, label: 'ROIC', formula: 'NOPAT / 投下資本' },
      { level: 1, label: 'NOPATマージン', formula: 'NOPAT / 売上高' },
      { level: 1, label: '投下資本回転率', formula: '売上高 / 投下資本' },
      { level: 2, label: '売上総利益率', parent: 'NOPATマージン' },
      { level: 2, label: '販管費率', parent: 'NOPATマージン' },
      { level: 2, label: '運転資本', parent: '投下資本回転率' },
      { level: 2, label: '固定資産', parent: '投下資本回転率' }
    ]
  }
});

/**
 * Calculate Factor 2 format score
 * @param {Object} checks - { 'F2-1': boolean, 'F2-2': boolean, 'F2-3': boolean }
 * @returns {number} Format score
 */
export const calculateFactor2FormatScore = (checks) => {
  return FACTOR_2_CRITERIA.format.reduce((total, criterion) => {
    return total + (checks[criterion.id] ? criterion.maxPoints : 0);
  }, 0);
};

/**
 * Calculate Factor 2 quality score
 * @param {Object} checks - { 'Q2-1': boolean, ... }
 * @returns {number} Quality score
 */
export const calculateFactor2QualityScore = (checks) => {
  return FACTOR_2_CRITERIA.quality.reduce((total, criterion) => {
    return total + (checks[criterion.id] ? criterion.maxPoints : 0);
  }, 0);
};

/**
 * Calculate total Factor 2 score
 * @param {Object} formatChecks
 * @param {Object} qualityChecks
 * @returns {{ format: number, quality: number, total: number, maxScore: number }}
 */
export const calculateFactor2Total = (formatChecks, qualityChecks) => {
  const format = calculateFactor2FormatScore(formatChecks);
  const quality = calculateFactor2QualityScore(qualityChecks);
  const maxFormat = FACTOR_2_CRITERIA.format.reduce((t, c) => t + c.maxPoints, 0);
  const maxQuality = FACTOR_2_CRITERIA.quality.reduce((t, c) => t + c.maxPoints, 0);

  return Object.freeze({
    format,
    quality,
    total: format + quality,
    maxScore: maxFormat + maxQuality,
    maxFormat,
    maxQuality
  });
};

/**
 * Calculate 価値創造額 from Investor perspective - Pure function
 * 価値創造額 = 投下資本 × WACC × (ROIC/WACC - 1)
 * @param {number} investedCapital - 投下資本
 * @param {number} roic - ROIC (as decimal, e.g., 0.08 for 8%)
 * @param {number} wacc - WACC (as decimal, e.g., 0.05 for 5%)
 * @returns {{ valueCreation: number, roicWaccRatio: number, height: number, width: number }}
 */
export const calculateValueCreationInvestor = (investedCapital, roic, wacc) => {
  const roicWaccRatio = wacc > 0 ? roic / wacc : 0;
  const spreadFactor = roicWaccRatio - 1;
  const valueCreation = investedCapital * wacc * spreadFactor;

  return Object.freeze({
    valueCreation,
    roicWaccRatio,
    spreadFactor,
    height: wacc * spreadFactor * 100,  // 高さ = WACC × (ROIC/WACC - 1) in %
    width: investedCapital,  // 横幅 = 投下資本
    isValueCreating: spreadFactor > 0
  });
};

/**
 * Calculate 価値創造額 from Manager perspective - Pure function
 * 価値創造額 = 売上高 × (NOPATマージン - WACC × 投下資本売上高比)
 * @param {number} revenue - 売上高
 * @param {number} nopatMargin - NOPATマージン (as decimal)
 * @param {number} wacc - WACC (as decimal)
 * @param {number} icToRevenue - 投下資本売上高比 (as decimal)
 * @returns {{ valueCreation: number, spreadMargin: number, height: number, width: number }}
 */
export const calculateValueCreationManager = (revenue, nopatMargin, wacc, icToRevenue) => {
  const waccIcRev = wacc * icToRevenue;
  const spreadMargin = nopatMargin - waccIcRev;
  const valueCreation = revenue * spreadMargin;

  return Object.freeze({
    valueCreation,
    spreadMargin,
    waccIcRev,
    height: spreadMargin * 100,  // 高さ = スプレッドマージン in %
    width: revenue,  // 横幅 = 売上高
    isValueCreating: spreadMargin > 0
  });
};

/**
 * Generate improvement suggestions for Factor 2
 * @param {Object} formatChecks
 * @param {Object} qualityChecks
 * @returns {Array<{ priority: string, item: string, suggestion: string, stakeholder: string }>}
 */
export const generateFactor2Improvements = (formatChecks, qualityChecks) => {
  const improvements = [];

  // Format improvements
  if (!formatChecks['F2-1']) {
    improvements.push({
      priority: 'high',
      item: 'F2-1',
      suggestion: 'ROE/ROIC分解（DuPont分析）を決算説明資料に掲載',
      stakeholder: '市川CFO',
      yoshidaPhase: '遂行機能'
    });
  }
  if (!formatChecks['F2-2']) {
    improvements.push({
      priority: 'high',
      item: 'F2-2',
      suggestion: '事業セグメント別ROIC分析を開示（収益性と資本効率の可視化）',
      stakeholder: '市川CFO',
      yoshidaPhase: '遂行機能'
    });
  }
  if (!formatChecks['F2-3']) {
    improvements.push({
      priority: 'medium',
      item: 'F2-3',
      suggestion: '3年以上の時系列推移グラフを作成',
      stakeholder: 'CFO部下',
      yoshidaPhase: '構成機能'
    });
  }

  // Quality improvements
  if (!qualityChecks['Q2-1']) {
    improvements.push({
      priority: 'high',
      item: 'Q2-1',
      suggestion: '価値創造額（投下資本×WACC×(ROIC/WACC-1)）を算出・開示',
      stakeholder: 'JPR + 市川CFO',
      yoshidaPhase: '循環機能'
    });
  }
  if (!qualityChecks['Q2-2']) {
    improvements.push({
      priority: 'medium',
      item: 'Q2-2',
      suggestion: '同業他社とのROIC/WACC/価値創造額比較分析を実施',
      stakeholder: 'JPR',
      yoshidaPhase: '構成機能'
    });
  }
  if (!qualityChecks['Q2-3']) {
    improvements.push({
      priority: 'medium',
      item: 'Q2-3',
      suggestion: '経営者目線の分解式（売上高 × (NOPATマージン - WACC×IC比)）を活用',
      stakeholder: 'JPR + 市川CFO',
      yoshidaPhase: '遂行機能'
    });
  }
  if (!qualityChecks['Q2-4']) {
    improvements.push({
      priority: 'low',
      item: 'Q2-4',
      suggestion: 'GCC9BOXフレームワークでの10年予測モデル構築',
      stakeholder: 'JPR',
      yoshidaPhase: '循環機能'
    });
  }

  return Object.freeze(improvements);
};

// ============================================================================
// EXPORT ALL FACTOR FUNCTIONS (will be extended for factors 3-12)
// ============================================================================

export default {
  TSE_FACTORS,
  FACTOR_1_CRITERIA,
  FACTOR_2_CRITERIA,
  VALUE_CREATION_FORMULAS,
  calculateFactor1FormatScore,
  calculateFactor1QualityScore,
  calculateFactor1Total,
  calculateFactor2FormatScore,
  calculateFactor2QualityScore,
  calculateFactor2Total,
  calculateValueCreationInvestor,
  calculateValueCreationManager,
  calculatePercentage,
  getRatingLevel,
  generateStarRating,
  calculateGap,
  generateFactor1Improvements,
  generateFactor2Improvements
};
