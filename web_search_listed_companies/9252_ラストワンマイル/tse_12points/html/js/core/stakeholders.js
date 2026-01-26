/**
 * Stakeholder Roles Pure Functions Module
 *
 * Defines stakeholder roles and their responsibilities in IR improvement
 * Based on the design document's stakeholder structure
 *
 * @module stakeholders
 * @version 1.0.0
 * @date 2026-01-26
 */

// ============================================================================
// STAKEHOLDER DEFINITIONS (Immutable)
// ============================================================================

export const STAKEHOLDERS = Object.freeze({
  // LastOneMile Internal
  CHAIRMAN: {
    id: 'chairman',
    name: '渡辺会長',
    nameEn: 'Chairman Watanabe',
    organization: 'LastOneMile',
    level: 'executive',
    role: '経営判断・承認',
    responsibilities: [
      '最終意思決定',
      '株主総会対応',
      'IR方針の承認',
      '投資家との直接対話'
    ],
    accessLevel: 'full',
    dashboardView: 'executive-summary'
  },
  BOARD_INTERNAL: {
    id: 'board-internal',
    name: '社内取締役',
    nameEn: 'Internal Directors',
    organization: 'LastOneMile',
    level: 'board',
    role: '議決・監督',
    responsibilities: [
      '取締役会での議決',
      '業務執行の監督',
      'リスク管理'
    ],
    accessLevel: 'board',
    dashboardView: 'board-summary'
  },
  BOARD_EXTERNAL: {
    id: 'board-external',
    name: '社外取締役',
    nameEn: 'External Directors',
    organization: 'LastOneMile',
    level: 'board',
    role: '独立監督・助言',
    responsibilities: [
      '独立した視点での監督',
      '利益相反の監視',
      'ガバナンス助言'
    ],
    accessLevel: 'board',
    dashboardView: 'board-summary'
  },
  CFO: {
    id: 'cfo',
    name: '市川CFO',
    nameEn: 'CFO Ichikawa',
    organization: 'LastOneMile',
    level: 'executive',
    role: '財務・IR統括',
    responsibilities: [
      'IR戦略の立案・実行',
      '財務情報の管理',
      '投資家対話の実施',
      '開示資料の作成統括',
      '資本コスト計算'
    ],
    accessLevel: 'full',
    dashboardView: 'operational-detail'
  },
  CFO_STAFF: {
    id: 'cfo-staff',
    name: 'CFO部下',
    nameEn: 'CFO Staff',
    organization: 'LastOneMile',
    level: 'staff',
    role: '実務担当',
    responsibilities: [
      'データ収集・分析',
      '資料作成',
      '投資家対応の準備'
    ],
    accessLevel: 'operational',
    dashboardView: 'task-detail'
  },

  // External
  INVESTOR: {
    id: 'investor',
    name: '投資家',
    nameEn: 'Investors',
    organization: 'External',
    level: 'external',
    role: '株主・対話相手',
    responsibilities: [
      '投資判断',
      '対話への参加',
      'フィードバック提供'
    ],
    accessLevel: 'public',
    dashboardView: 'public-ir'
  },
  TSE: {
    id: 'tse',
    name: '東証',
    nameEn: 'Tokyo Stock Exchange',
    organization: 'Regulator',
    level: 'regulator',
    role: '規制・ガイダンス',
    responsibilities: [
      '上場規則の設定',
      '12因子ガイダンスの提供',
      'コーポレートガバナンス監視'
    ],
    accessLevel: 'public',
    dashboardView: 'compliance'
  },
  JPR: {
    id: 'jpr',
    name: 'JPR',
    nameEn: 'J-Phoenix Research',
    organization: 'Consultant',
    level: 'consultant',
    role: 'IR改善支援',
    responsibilities: [
      'TSE 12因子評価',
      'TSE 12因子分析',
      '改善提案の作成',
      '投資家視点のアドバイス',
      'ベンチマーク分析'
    ],
    accessLevel: 'consultant',
    dashboardView: 'full-analysis'
  }
});

// ============================================================================
// STAKEHOLDER FUNCTIONS (Pure)
// ============================================================================

/**
 * Get stakeholder by ID
 * @param {string} id
 * @returns {Object|null}
 */
export const getStakeholderById = (id) =>
  Object.values(STAKEHOLDERS).find(s => s.id === id) || null;

/**
 * Get stakeholders by organization
 * @param {string} org - 'LastOneMile', 'External', 'Regulator', 'Consultant'
 * @returns {Array}
 */
export const getStakeholdersByOrg = (org) =>
  Object.values(STAKEHOLDERS).filter(s => s.organization === org);

/**
 * Get stakeholders by access level
 * @param {string} level - 'full', 'board', 'operational', 'public', 'consultant'
 * @returns {Array}
 */
export const getStakeholdersByAccessLevel = (level) =>
  Object.values(STAKEHOLDERS).filter(s => s.accessLevel === level);

/**
 * Check if stakeholder can view a specific dashboard
 * @param {string} stakeholderId
 * @param {string} dashboardType
 * @returns {boolean}
 */
export const canViewDashboard = (stakeholderId, dashboardType) => {
  const stakeholder = getStakeholderById(stakeholderId);
  if (!stakeholder) return false;

  const accessHierarchy = {
    'full': ['executive-summary', 'board-summary', 'operational-detail', 'task-detail', 'public-ir', 'full-analysis'],
    'consultant': ['executive-summary', 'board-summary', 'operational-detail', 'task-detail', 'public-ir', 'full-analysis'],
    'board': ['board-summary', 'public-ir'],
    'operational': ['operational-detail', 'task-detail', 'public-ir'],
    'public': ['public-ir']
  };

  return (accessHierarchy[stakeholder.accessLevel] || []).includes(dashboardType);
};

// ============================================================================
// STAKEHOLDER ACTION ASSIGNMENTS
// ============================================================================

/**
 * Assign improvement action to appropriate stakeholder
 * @param {Object} improvement - { priority, item, suggestion, ... }
 * @returns {Object} - Improvement with assigned stakeholder details
 */
export const assignStakeholder = (improvement) => {
  // Map action types to stakeholders
  const actionMapping = {
    '資本コスト': 'cfo',
    'WACC': 'cfo',
    '財務': 'cfo',
    '開示': 'cfo',
    '投資家': 'cfo',
    '対話': 'cfo',
    '取締役会': 'board-internal',
    '経営': 'chairman',
    '分析': 'jpr',
    'ベンチマーク': 'jpr',
    'サーベイ': 'jpr'
  };

  // Find matching stakeholder based on suggestion content
  let assignedId = 'cfo'; // default
  for (const [keyword, stakeholderId] of Object.entries(actionMapping)) {
    if (improvement.suggestion.includes(keyword)) {
      assignedId = stakeholderId;
      break;
    }
  }

  const stakeholder = getStakeholderById(assignedId);

  return Object.freeze({
    ...improvement,
    assignedTo: stakeholder,
    assignedToId: assignedId
  });
};

/**
 * Get all improvements grouped by stakeholder
 * @param {Array} improvements
 * @returns {Object} - { stakeholderId: [improvements], ... }
 */
export const groupImprovementsByStakeholder = (improvements) => {
  return improvements.reduce((groups, improvement) => {
    const assigned = assignStakeholder(improvement);
    const id = assigned.assignedToId;
    return {
      ...groups,
      [id]: [...(groups[id] || []), assigned]
    };
  }, {});
};

// ============================================================================
// RACI MATRIX FUNCTIONS
// ============================================================================

/**
 * RACI roles for TSE 12 factors
 * R = Responsible, A = Accountable, C = Consulted, I = Informed
 */
export const FACTOR_RACI = Object.freeze({
  1: { // Factor 1: 資本コスト認識
    R: ['cfo', 'cfo-staff'],
    A: ['chairman'],
    C: ['jpr', 'board-external'],
    I: ['board-internal', 'investor']
  },
  2: { // Factor 2: 多面的分析
    R: ['cfo', 'jpr'],
    A: ['cfo'],
    C: ['board-internal'],
    I: ['chairman', 'investor']
  }
  // ... extend for all 12 factors
});

/**
 * Get RACI for a specific factor
 * @param {number} factorId
 * @returns {Object|null}
 */
export const getFactorRACI = (factorId) => FACTOR_RACI[factorId] || null;

/**
 * Get stakeholders with specific RACI role for a factor
 * @param {number} factorId
 * @param {string} raciRole - 'R', 'A', 'C', or 'I'
 * @returns {Array} Array of stakeholder objects
 */
export const getStakeholdersByRACI = (factorId, raciRole) => {
  const raci = getFactorRACI(factorId);
  if (!raci || !raci[raciRole]) return [];
  return raci[raciRole].map(id => getStakeholderById(id)).filter(Boolean);
};

export default {
  STAKEHOLDERS,
  getStakeholderById,
  getStakeholdersByOrg,
  getStakeholdersByAccessLevel,
  canViewDashboard,
  assignStakeholder,
  groupImprovementsByStakeholder,
  FACTOR_RACI,
  getFactorRACI,
  getStakeholdersByRACI
};
