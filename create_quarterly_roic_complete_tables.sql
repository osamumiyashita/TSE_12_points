-- =====================================================
-- Create Complete Quarterly ROIC Tables with All Columns
-- =====================================================
-- Purpose: Store complete ROIC_P__2__QTR_org data (245 columns) with historical tracking
-- Source: GCC9BOX.xlsm sheet ROIC_P__2__QTR_org
-- Timestamp source: trading!D2
-- Created: 2025-12-08
-- =====================================================

-- First, create Japanese-English column mapping table
CREATE TABLE IF NOT EXISTS excel.column_mapping (
    id SERIAL PRIMARY KEY,
    table_name VARCHAR(100) NOT NULL,
    column_name_en VARCHAR(100) NOT NULL,
    column_name_jp VARCHAR(100) NOT NULL,
    data_type VARCHAR(50),
    column_order INTEGER,
    description TEXT,
    CONSTRAINT unique_mapping UNIQUE (table_name, column_name_en)
);

-- Insert column mappings for quarterly_roic_data table
INSERT INTO excel.column_mapping (table_name, column_name_en, column_name_jp, data_type, column_order) VALUES
('quarterly_roic_data', 'securities_code', 'code', 'VARCHAR(10)', 1),
('quarterly_roic_data', 'company_name_jp', '日本語名称', 'VARCHAR(500)', 2),
-- Cash and deposits (現預金)
('quarterly_roic_data', 'cash_deposits_5q', '5期前現預金', 'NUMERIC', 3),
('quarterly_roic_data', 'cash_deposits_4q', '4期前現預金', 'NUMERIC', 4),
('quarterly_roic_data', 'cash_deposits_3q', '3期前現預金', 'NUMERIC', 5),
('quarterly_roic_data', 'cash_deposits_2q', '2期前現預金', 'NUMERIC', 6),
('quarterly_roic_data', 'cash_deposits_1q', '1期前現預金', 'NUMERIC', 7),
('quarterly_roic_data', 'cash_deposits_0q', '0期前現預金', 'NUMERIC', 8),
-- Short-term securities (短期有価証券)
('quarterly_roic_data', 'short_term_securities_5q', '5期前短期有価証券', 'NUMERIC', 9),
('quarterly_roic_data', 'short_term_securities_4q', '4期前短期有価証券', 'NUMERIC', 10),
('quarterly_roic_data', 'short_term_securities_3q', '3期前短期有価証券', 'NUMERIC', 11),
('quarterly_roic_data', 'short_term_securities_2q', '2期前短期有価証券', 'NUMERIC', 12),
('quarterly_roic_data', 'short_term_securities_1q', '1期前短期有価証券', 'NUMERIC', 13),
('quarterly_roic_data', 'short_term_securities_0q', '0期前短期有価証券', 'NUMERIC', 14),
-- Trade receivables (売上債権)
('quarterly_roic_data', 'trade_receivables_5q', '5期前売上債権', 'NUMERIC', 15),
('quarterly_roic_data', 'trade_receivables_4q', '4期前売上債権', 'NUMERIC', 16),
('quarterly_roic_data', 'trade_receivables_3q', '3期前売上債権', 'NUMERIC', 17),
('quarterly_roic_data', 'trade_receivables_2q', '2期前売上債権', 'NUMERIC', 18),
('quarterly_roic_data', 'trade_receivables_1q', '1期前売上債権', 'NUMERIC', 19),
('quarterly_roic_data', 'trade_receivables_0q', '0期前売上債権', 'NUMERIC', 20),
-- Inventory (棚卸資産)
('quarterly_roic_data', 'inventory_5q', '5期前棚卸資産', 'NUMERIC', 21),
('quarterly_roic_data', 'inventory_4q', '4期前棚卸資産', 'NUMERIC', 22),
('quarterly_roic_data', 'inventory_3q', '3期前棚卸資産', 'NUMERIC', 23),
('quarterly_roic_data', 'inventory_2q', '2期前棚卸資産', 'NUMERIC', 24),
('quarterly_roic_data', 'inventory_1q', '1期前棚卸資産', 'NUMERIC', 25),
('quarterly_roic_data', 'inventory_0q', '0期前棚卸資産', 'NUMERIC', 26),
-- Current assets (流動資産)
('quarterly_roic_data', 'current_assets_5q', '5期前流動資産', 'NUMERIC', 27),
('quarterly_roic_data', 'current_assets_4q', '4期前流動資産', 'NUMERIC', 28),
('quarterly_roic_data', 'current_assets_3q', '3期前流動資産', 'NUMERIC', 29),
('quarterly_roic_data', 'current_assets_2q', '2期前流動資産', 'NUMERIC', 30),
('quarterly_roic_data', 'current_assets_1q', '1期前流動資産', 'NUMERIC', 31),
('quarterly_roic_data', 'current_assets_0q', '0期前流動資産', 'NUMERIC', 32),
-- Tangible fixed assets (有形固定資産)
('quarterly_roic_data', 'tangible_assets_5q', '5期前有形固定資産', 'NUMERIC', 33),
('quarterly_roic_data', 'tangible_assets_4q', '4期前有形固定資産', 'NUMERIC', 34),
('quarterly_roic_data', 'tangible_assets_3q', '3期前有形固定資産', 'NUMERIC', 35),
('quarterly_roic_data', 'tangible_assets_2q', '2期前有形固定資産', 'NUMERIC', 36),
('quarterly_roic_data', 'tangible_assets_1q', '1期前有形固定資産', 'NUMERIC', 37),
('quarterly_roic_data', 'tangible_assets_0q', '0期前有形固定資産', 'NUMERIC', 38),
-- Depreciable assets (償却対象資産)
('quarterly_roic_data', 'depreciable_assets_5q', '5期前償却対象資産', 'NUMERIC', 39),
('quarterly_roic_data', 'depreciable_assets_4q', '4期前償却対象資産', 'NUMERIC', 40),
('quarterly_roic_data', 'depreciable_assets_3q', '3期前償却対象資産', 'NUMERIC', 41),
('quarterly_roic_data', 'depreciable_assets_2q', '2期前償却対象資産', 'NUMERIC', 42),
('quarterly_roic_data', 'depreciable_assets_1q', '1期前償却対象資産', 'NUMERIC', 43),
('quarterly_roic_data', 'depreciable_assets_0q', '0期前償却対象資産', 'NUMERIC', 44),
-- Land (土地)
('quarterly_roic_data', 'land_5q', '5期前土地', 'NUMERIC', 45),
('quarterly_roic_data', 'land_4q', '4期前土地', 'NUMERIC', 46),
('quarterly_roic_data', 'land_3q', '3期前土地', 'NUMERIC', 47),
('quarterly_roic_data', 'land_2q', '2期前土地', 'NUMERIC', 48),
('quarterly_roic_data', 'land_1q', '1期前土地', 'NUMERIC', 49),
('quarterly_roic_data', 'land_0q', '0期前土地', 'NUMERIC', 50),
-- Investment securities (投資有価証券)
('quarterly_roic_data', 'investment_securities_5q', '5期前投資有価証券', 'NUMERIC', 51),
('quarterly_roic_data', 'investment_securities_4q', '4期前投資有価証券', 'NUMERIC', 52),
('quarterly_roic_data', 'investment_securities_3q', '3期前投資有価証券', 'NUMERIC', 53),
('quarterly_roic_data', 'investment_securities_2q', '2期前投資有価証券', 'NUMERIC', 54),
('quarterly_roic_data', 'investment_securities_1q', '1期前投資有価証券', 'NUMERIC', 55),
('quarterly_roic_data', 'investment_securities_0q', '0期前投資有価証券', 'NUMERIC', 56),
-- Total assets (総資産)
('quarterly_roic_data', 'total_assets_5q', '5期前総資産', 'NUMERIC', 57),
('quarterly_roic_data', 'total_assets_4q', '4期前総資産', 'NUMERIC', 58),
('quarterly_roic_data', 'total_assets_3q', '3期前総資産', 'NUMERIC', 59),
('quarterly_roic_data', 'total_assets_2q', '2期前総資産', 'NUMERIC', 60),
('quarterly_roic_data', 'total_assets_1q', '1期前総資産', 'NUMERIC', 61),
('quarterly_roic_data', 'total_assets_0q', '0期前総資産', 'NUMERIC', 62),
-- Trade payables (支払債務)
('quarterly_roic_data', 'trade_payables_5q', '5期前支払債務', 'NUMERIC', 63),
('quarterly_roic_data', 'trade_payables_4q', '4期前支払債務', 'NUMERIC', 64),
('quarterly_roic_data', 'trade_payables_3q', '3期前支払債務', 'NUMERIC', 65),
('quarterly_roic_data', 'trade_payables_2q', '2期前支払債務', 'NUMERIC', 66),
('quarterly_roic_data', 'trade_payables_1q', '1期前支払債務', 'NUMERIC', 67),
('quarterly_roic_data', 'trade_payables_0q', '0期前支払債務', 'NUMERIC', 68),
-- Current liabilities (流動負債)
('quarterly_roic_data', 'current_liabilities_5q', '5期前流動負債', 'NUMERIC', 69),
('quarterly_roic_data', 'current_liabilities_4q', '4期前流動負債', 'NUMERIC', 70),
('quarterly_roic_data', 'current_liabilities_3q', '3期前流動負債', 'NUMERIC', 71),
('quarterly_roic_data', 'current_liabilities_2q', '2期前流動負債', 'NUMERIC', 72),
('quarterly_roic_data', 'current_liabilities_1q', '1期前流動負債', 'NUMERIC', 73),
('quarterly_roic_data', 'current_liabilities_0q', '0期前流動負債', 'NUMERIC', 74),
-- Short-term interest-bearing debt (短期有利子負債)
('quarterly_roic_data', 'short_term_debt_5q', '5期前短期有利子負債', 'NUMERIC', 75),
('quarterly_roic_data', 'short_term_debt_4q', '4期前短期有利子負債', 'NUMERIC', 76),
('quarterly_roic_data', 'short_term_debt_3q', '3期前短期有利子負債', 'NUMERIC', 77),
('quarterly_roic_data', 'short_term_debt_2q', '2期前短期有利子負債', 'NUMERIC', 78),
('quarterly_roic_data', 'short_term_debt_1q', '1期前短期有利子負債', 'NUMERIC', 79),
('quarterly_roic_data', 'short_term_debt_0q', '0期前短期有利子負債', 'NUMERIC', 80),
-- Fixed liabilities (固定負債)
('quarterly_roic_data', 'fixed_liabilities_5q', '5期前固定負債', 'NUMERIC', 81),
('quarterly_roic_data', 'fixed_liabilities_4q', '4期前固定負債', 'NUMERIC', 82),
('quarterly_roic_data', 'fixed_liabilities_3q', '3期前固定負債', 'NUMERIC', 83),
('quarterly_roic_data', 'fixed_liabilities_2q', '2期前固定負債', 'NUMERIC', 84),
('quarterly_roic_data', 'fixed_liabilities_1q', '1期前固定負債', 'NUMERIC', 85),
('quarterly_roic_data', 'fixed_liabilities_0q', '0期前固定負債', 'NUMERIC', 86),
-- Long-term interest-bearing debt (長期有利子負債)
('quarterly_roic_data', 'long_term_debt_5q', '5期前長期有利子負債', 'NUMERIC', 87),
('quarterly_roic_data', 'long_term_debt_4q', '4期前長期有利子負債', 'NUMERIC', 88),
('quarterly_roic_data', 'long_term_debt_3q', '3期前長期有利子負債', 'NUMERIC', 89),
('quarterly_roic_data', 'long_term_debt_2q', '2期前長期有利子負債', 'NUMERIC', 90),
('quarterly_roic_data', 'long_term_debt_1q', '1期前長期有利子負債', 'NUMERIC', 91),
('quarterly_roic_data', 'long_term_debt_0q', '0期前長期有利子負債', 'NUMERIC', 92),
-- Total interest-bearing debt (有利子負債)
('quarterly_roic_data', 'total_debt_5q', '5期前有利子負債', 'NUMERIC', 93),
('quarterly_roic_data', 'total_debt_4q', '4期前有利子負債', 'NUMERIC', 94),
('quarterly_roic_data', 'total_debt_3q', '3期前有利子負債', 'NUMERIC', 95),
('quarterly_roic_data', 'total_debt_2q', '2期前有利子負債', 'NUMERIC', 96),
('quarterly_roic_data', 'total_debt_1q', '1期前有利子負債', 'NUMERIC', 97),
('quarterly_roic_data', 'total_debt_0q', '0期前有利子負債', 'NUMERIC', 98),
-- Total liabilities (負債合計)
('quarterly_roic_data', 'total_liabilities_5q', '5期前負債合計', 'NUMERIC', 99),
('quarterly_roic_data', 'total_liabilities_4q', '4期前負債合計', 'NUMERIC', 100),
('quarterly_roic_data', 'total_liabilities_3q', '3期前負債合計', 'NUMERIC', 101),
('quarterly_roic_data', 'total_liabilities_2q', '2期前負債合計', 'NUMERIC', 102),
('quarterly_roic_data', 'total_liabilities_1q', '1期前負債合計', 'NUMERIC', 103),
('quarterly_roic_data', 'total_liabilities_0q', '0期前負債合計', 'NUMERIC', 104),
-- Net assets (純資産)
('quarterly_roic_data', 'net_assets_5q', '5期前純資産', 'NUMERIC', 105),
('quarterly_roic_data', 'net_assets_4q', '4期前純資産', 'NUMERIC', 106),
('quarterly_roic_data', 'net_assets_3q', '3期前純資産', 'NUMERIC', 107),
('quarterly_roic_data', 'net_assets_2q', '2期前純資産', 'NUMERIC', 108),
('quarterly_roic_data', 'net_assets_1q', '1期前純資産', 'NUMERIC', 109),
('quarterly_roic_data', 'net_assets_0q', '0期前純資産', 'NUMERIC', 110),
-- Shareholders' equity (株主資本)
('quarterly_roic_data', 'shareholders_equity_5q', '5期前株主資本', 'NUMERIC', 111),
('quarterly_roic_data', 'shareholders_equity_4q', '4期前株主資本', 'NUMERIC', 112),
('quarterly_roic_data', 'shareholders_equity_3q', '3期前株主資本', 'NUMERIC', 113),
('quarterly_roic_data', 'shareholders_equity_2q', '2期前株主資本', 'NUMERIC', 114),
('quarterly_roic_data', 'shareholders_equity_1q', '1期前株主資本', 'NUMERIC', 115),
('quarterly_roic_data', 'shareholders_equity_0q', '0期前株主資本', 'NUMERIC', 116),
-- Minority interests (少数株主資本)
('quarterly_roic_data', 'minority_interests_5q', '5期前少数株主資本', 'NUMERIC', 117),
('quarterly_roic_data', 'minority_interests_4q', '4期前少数株主資本', 'NUMERIC', 118),
('quarterly_roic_data', 'minority_interests_3q', '3期前少数株主資本', 'NUMERIC', 119),
('quarterly_roic_data', 'minority_interests_2q', '2期前少数株主資本', 'NUMERIC', 120),
('quarterly_roic_data', 'minority_interests_1q', '1期前少数株主資本', 'NUMERIC', 121),
('quarterly_roic_data', 'minority_interests_0q', '0期前少数株主資本', 'NUMERIC', 122),
-- Land revaluation (土地再評価差額金)
('quarterly_roic_data', 'land_revaluation_5q', '5期前土地再評価差額金', 'NUMERIC', 123),
('quarterly_roic_data', 'land_revaluation_4q', '4期前土地再評価差額金', 'NUMERIC', 124),
('quarterly_roic_data', 'land_revaluation_3q', '3期前土地再評価差額金', 'NUMERIC', 125),
('quarterly_roic_data', 'land_revaluation_2q', '2期前土地再評価差額金', 'NUMERIC', 126),
('quarterly_roic_data', 'land_revaluation_1q', '1期前土地再評価差額金', 'NUMERIC', 127),
('quarterly_roic_data', 'land_revaluation_0q', '0期前土地再評価差額金', 'NUMERIC', 128),
-- Other securities valuation (その他有価証券評価差額金)
('quarterly_roic_data', 'securities_valuation_5q', '5期前その他有価証券評価差額金', 'NUMERIC', 129),
('quarterly_roic_data', 'securities_valuation_4q', '4期前その他有価証券評価差額金', 'NUMERIC', 130),
('quarterly_roic_data', 'securities_valuation_3q', '3期前その他有価証券評価差額金', 'NUMERIC', 131),
('quarterly_roic_data', 'securities_valuation_2q', '2期前その他有価証券評価差額金', 'NUMERIC', 132),
('quarterly_roic_data', 'securities_valuation_1q', '1期前その他有価証券評価差額金', 'NUMERIC', 133),
('quarterly_roic_data', 'securities_valuation_0q', '0期前その他有価証券評価差額金', 'NUMERIC', 134),
-- Foreign currency translation (為替換算調整勘定)
('quarterly_roic_data', 'forex_translation_5q', '5期前為替換算調整勘定', 'NUMERIC', 135),
('quarterly_roic_data', 'forex_translation_4q', '4期前為替換算調整勘定', 'NUMERIC', 136),
('quarterly_roic_data', 'forex_translation_3q', '3期前為替換算調整勘定', 'NUMERIC', 137),
('quarterly_roic_data', 'forex_translation_2q', '2期前為替換算調整勘定', 'NUMERIC', 138),
('quarterly_roic_data', 'forex_translation_1q', '1期前為替換算調整勘定', 'NUMERIC', 139),
('quarterly_roic_data', 'forex_translation_0q', '0期前為替換算調整勘定', 'NUMERIC', 140),
-- Deferred hedge gains/losses (繰延ヘッジ損益)
('quarterly_roic_data', 'deferred_hedge_5q', '5期前繰延ヘッジ損益', 'NUMERIC', 141),
('quarterly_roic_data', 'deferred_hedge_4q', '4期前繰延ヘッジ損益', 'NUMERIC', 142),
('quarterly_roic_data', 'deferred_hedge_3q', '3期前繰延ヘッジ損益', 'NUMERIC', 143),
('quarterly_roic_data', 'deferred_hedge_2q', '2期前繰延ヘッジ損益', 'NUMERIC', 144),
('quarterly_roic_data', 'deferred_hedge_1q', '1期前繰延ヘッジ損益', 'NUMERIC', 145),
('quarterly_roic_data', 'deferred_hedge_0q', '0期前繰延ヘッジ損益', 'NUMERIC', 146),
-- Fiscal year end dates (年度末月日)
('quarterly_roic_data', 'fiscal_year_end_5q', '5期前年度末月日', 'DATE', 147),
('quarterly_roic_data', 'fiscal_year_end_4q', '4期前年度末月日', 'DATE', 148),
('quarterly_roic_data', 'fiscal_year_end_3q', '3期前年度末月日', 'DATE', 149),
('quarterly_roic_data', 'fiscal_year_end_2q', '2期前年度末月日', 'DATE', 150),
('quarterly_roic_data', 'fiscal_year_end_1q', '1期前年度末月日', 'DATE', 151),
('quarterly_roic_data', 'fiscal_year_end_0q', '0期前年度末月日', 'DATE', 152),
-- Goodwill (のれん)
('quarterly_roic_data', 'goodwill_5q', '5期前のれん', 'NUMERIC', 153),
('quarterly_roic_data', 'goodwill_4q', '4期前のれん', 'NUMERIC', 154),
('quarterly_roic_data', 'goodwill_3q', '3期前のれん', 'NUMERIC', 155),
('quarterly_roic_data', 'goodwill_2q', '2期前のれん', 'NUMERIC', 156),
('quarterly_roic_data', 'goodwill_1q', '1期前のれん', 'NUMERIC', 157),
('quarterly_roic_data', 'goodwill_0q', '0期前のれん', 'NUMERIC', 158),
-- Year-Month identifiers
('quarterly_roic_data', 'yyyymm_5q', '5YYYYMM', 'VARCHAR(6)', 159),
('quarterly_roic_data', 'yyyymm_4q', '4YYYYMM', 'VARCHAR(6)', 160),
('quarterly_roic_data', 'yyyymm_3q', '3YYYYMM', 'VARCHAR(6)', 161),
('quarterly_roic_data', 'yyyymm_2q', '2YYYYMM', 'VARCHAR(6)', 162),
('quarterly_roic_data', 'yyyymm_1q', '1YYYYMM', 'VARCHAR(6)', 163),
('quarterly_roic_data', 'yyyymm_0q', '0YYYYMM', 'VARCHAR(6)', 164),
-- Tax rates
('quarterly_roic_data', 'tax_rate_5q', '5Tax', 'NUMERIC', 165),
('quarterly_roic_data', 'tax_rate_4q', '4Tax', 'NUMERIC', 166),
('quarterly_roic_data', 'tax_rate_3q', '3Tax', 'NUMERIC', 167),
('quarterly_roic_data', 'tax_rate_2q', '2Tax', 'NUMERIC', 168),
('quarterly_roic_data', 'tax_rate_1q', '1Tax', 'NUMERIC', 169),
-- NOPAT (Net Operating Profit After Tax)
('quarterly_roic_data', 'nopat_4q', 'NOPAT-4', 'NUMERIC', 170),
('quarterly_roic_data', 'nopat_3q', 'NOPAT-3', 'NUMERIC', 171),
('quarterly_roic_data', 'nopat_2q', 'NOPAT-2', 'NUMERIC', 172),
('quarterly_roic_data', 'nopat_1q', 'NOPAT-1', 'NUMERIC', 173),
('quarterly_roic_data', 'nopat_0q', 'NOPAT-0', 'NUMERIC', 174),
-- Excess cash (余剰現預金)
('quarterly_roic_data', 'excess_cash_5q', '余剰現預金-5', 'NUMERIC', 175),
('quarterly_roic_data', 'excess_cash_4q', '余剰現預金-4', 'NUMERIC', 176),
('quarterly_roic_data', 'excess_cash_3q', '余剰現預金-3', 'NUMERIC', 177),
('quarterly_roic_data', 'excess_cash_2q', '余剰現預金-2', 'NUMERIC', 178),
('quarterly_roic_data', 'excess_cash_1q', '余剰現預金-1', 'NUMERIC', 179),
('quarterly_roic_data', 'excess_cash_0q', '余剰現預金-0', 'NUMERIC', 180),
-- Non-operating assets (非事業資産)
('quarterly_roic_data', 'non_operating_assets_5q', '非事業資産-5', 'NUMERIC', 181),
('quarterly_roic_data', 'non_operating_assets_4q', '非事業資産-4', 'NUMERIC', 182),
('quarterly_roic_data', 'non_operating_assets_3q', '非事業資産-3', 'NUMERIC', 183),
('quarterly_roic_data', 'non_operating_assets_2q', '非事業資産-2', 'NUMERIC', 184),
('quarterly_roic_data', 'non_operating_assets_1q', '非事業資産-1', 'NUMERIC', 185),
('quarterly_roic_data', 'non_operating_assets_0q', '非事業資産-0', 'NUMERIC', 186),
-- Non-debt current liabilities (有利子負債以外の流動負債)
('quarterly_roic_data', 'non_debt_current_liab_5q', '有利子負債以外の流動負債-5', 'NUMERIC', 187),
('quarterly_roic_data', 'non_debt_current_liab_4q', '有利子負債以外の流動負債-4', 'NUMERIC', 188),
('quarterly_roic_data', 'non_debt_current_liab_3q', '有利子負債以外の流動負債-3', 'NUMERIC', 189),
('quarterly_roic_data', 'non_debt_current_liab_2q', '有利子負債以外の流動負債-2', 'NUMERIC', 190),
('quarterly_roic_data', 'non_debt_current_liab_1q', '有利子負債以外の流動負債-1', 'NUMERIC', 191),
('quarterly_roic_data', 'non_debt_current_liab_0q', '有利子負債以外の流動負債-0', 'NUMERIC', 192),
-- Invested capital (投下資本)
('quarterly_roic_data', 'invested_capital_5q', '投下資本-5', 'NUMERIC', 193),
('quarterly_roic_data', 'invested_capital_4q', '投下資本-4', 'NUMERIC', 194),
('quarterly_roic_data', 'invested_capital_3q', '投下資本-3', 'NUMERIC', 195),
('quarterly_roic_data', 'invested_capital_2q', '投下資本-2', 'NUMERIC', 196),
('quarterly_roic_data', 'invested_capital_1q', '投下資本-1', 'NUMERIC', 197),
('quarterly_roic_data', 'invested_capital_0q', '投下資本-0', 'NUMERIC', 198),
-- ROIC calculations
('quarterly_roic_data', 'roic_4q', 'ROIC-4', 'NUMERIC', 199),
('quarterly_roic_data', 'roic_3q', 'ROIC-3', 'NUMERIC', 200),
('quarterly_roic_data', 'roic_2q', 'ROIC-2', 'NUMERIC', 201),
('quarterly_roic_data', 'roic_1q', 'ROIC-1', 'NUMERIC', 202),
('quarterly_roic_data', 'roic_0q', 'ROIC-0', 'NUMERIC', 203),
('quarterly_roic_data', 'roic_plus1', 'ROIC+1', 'NUMERIC', 204),
('quarterly_roic_data', 'roic_max', 'MAX', 'NUMERIC', 205),
('quarterly_roic_data', 'max_minus_roic', 'MAX-ROIC', 'NUMERIC', 206),
-- Adjustment items (調整項目)
('quarterly_roic_data', 'adjustment_5q', '調整項目-5', 'NUMERIC', 207),
('quarterly_roic_data', 'adjustment_4q', '調整項目-4', 'NUMERIC', 208),
('quarterly_roic_data', 'adjustment_3q', '調整項目-3', 'NUMERIC', 209),
('quarterly_roic_data', 'adjustment_2q', '調整項目-2', 'NUMERIC', 210),
('quarterly_roic_data', 'adjustment_1q', '調整項目-1', 'NUMERIC', 211),
('quarterly_roic_data', 'adjustment_0q', '調整項目-0', 'NUMERIC', 212),
-- IC metrics
('quarterly_roic_data', 'ic_5q', 'IC-5', 'NUMERIC', 213),
('quarterly_roic_data', 'ic_4q', 'IC-4', 'NUMERIC', 214),
('quarterly_roic_data', 'ic_3q', 'IC-3', 'NUMERIC', 215),
('quarterly_roic_data', 'ic_2q', 'IC-2', 'NUMERIC', 216),
('quarterly_roic_data', 'ic_1q', 'IC-1', 'NUMERIC', 217),
('quarterly_roic_data', 'ic_0q', 'IC-0', 'NUMERIC', 218),
-- NW metrics
('quarterly_roic_data', 'nw_5q', 'NW-5', 'NUMERIC', 219),
('quarterly_roic_data', 'nw_4q', 'NW-4', 'NUMERIC', 220),
('quarterly_roic_data', 'nw_3q', 'NW-3', 'NUMERIC', 221),
('quarterly_roic_data', 'nw_2q', 'NW-2', 'NUMERIC', 222),
('quarterly_roic_data', 'nw_1q', 'NW-1', 'NUMERIC', 223),
('quarterly_roic_data', 'nw_0q', 'NW-0', 'NUMERIC', 224),
-- GW metrics
('quarterly_roic_data', 'gw_5q', 'GW-5', 'NUMERIC', 225),
('quarterly_roic_data', 'gw_4q', 'GW-4', 'NUMERIC', 226),
('quarterly_roic_data', 'gw_3q', 'GW-3', 'NUMERIC', 227),
('quarterly_roic_data', 'gw_2q', 'GW-2', 'NUMERIC', 228),
('quarterly_roic_data', 'gw_1q', 'GW-1', 'NUMERIC', 229),
('quarterly_roic_data', 'gw_0q', 'GW-0', 'NUMERIC', 230),
-- Sales (売上高)
('quarterly_roic_data', 'sales_4q', '売上高-4', 'NUMERIC', 231),
('quarterly_roic_data', 'sales_3q', '売上高-3', 'NUMERIC', 232),
('quarterly_roic_data', 'sales_2q', '売上高-2', 'NUMERIC', 233),
('quarterly_roic_data', 'sales_1q', '売上高-1', 'NUMERIC', 234),
('quarterly_roic_data', 'sales_0q', '売上高-0', 'NUMERIC', 235),
('quarterly_roic_data', 'sales_plus1', '売上高+1', 'NUMERIC', 236),
-- Average ratios
('quarterly_roic_data', 'avg_4qtr_ic_sales_plus1', 'ave4QTR_IC/Sales+1', 'NUMERIC', 237),
('quarterly_roic_data', 'avg_4qtr_nw_sales_plus1', 'ave4QTR_NW/Sales+1', 'NUMERIC', 238),
('quarterly_roic_data', 'avg_4qtr_gw_sales_plus1', 'ave4QTR_GW/Sales+1', 'NUMERIC', 239),
-- Test columns
('quarterly_roic_data', 'test', 'TEST', 'NUMERIC', 240),
('quarterly_roic_data', 'test1', 'TEST1', 'NUMERIC', 241),
('quarterly_roic_data', 'test2', 'TEST2', 'NUMERIC', 242),
('quarterly_roic_data', 'test3', 'TEST3', 'NUMERIC', 243),
('quarterly_roic_data', 'check_flag', 'check', 'NUMERIC', 244),
('quarterly_roic_data', 'wacc8_jpr_num', 'WACC8.jpr_num', 'NUMERIC', 245)
ON CONFLICT (table_name, column_name_en) DO UPDATE
SET column_name_jp = EXCLUDED.column_name_jp,
    data_type = EXCLUDED.data_type,
    column_order = EXCLUDED.column_order;

-- Create the main quarterly ROIC data table with all 245 columns
CREATE TABLE IF NOT EXISTS excel.quarterly_roic_data (
    -- Primary key
    id SERIAL PRIMARY KEY,

    -- Core identifiers (columns 1-2)
    securities_code VARCHAR(10) NOT NULL,
    company_name_jp VARCHAR(500),

    -- Financial metrics for 6 quarters (columns 3-146)
    cash_deposits_5q NUMERIC, cash_deposits_4q NUMERIC, cash_deposits_3q NUMERIC,
    cash_deposits_2q NUMERIC, cash_deposits_1q NUMERIC, cash_deposits_0q NUMERIC,

    short_term_securities_5q NUMERIC, short_term_securities_4q NUMERIC, short_term_securities_3q NUMERIC,
    short_term_securities_2q NUMERIC, short_term_securities_1q NUMERIC, short_term_securities_0q NUMERIC,

    trade_receivables_5q NUMERIC, trade_receivables_4q NUMERIC, trade_receivables_3q NUMERIC,
    trade_receivables_2q NUMERIC, trade_receivables_1q NUMERIC, trade_receivables_0q NUMERIC,

    inventory_5q NUMERIC, inventory_4q NUMERIC, inventory_3q NUMERIC,
    inventory_2q NUMERIC, inventory_1q NUMERIC, inventory_0q NUMERIC,

    current_assets_5q NUMERIC, current_assets_4q NUMERIC, current_assets_3q NUMERIC,
    current_assets_2q NUMERIC, current_assets_1q NUMERIC, current_assets_0q NUMERIC,

    tangible_assets_5q NUMERIC, tangible_assets_4q NUMERIC, tangible_assets_3q NUMERIC,
    tangible_assets_2q NUMERIC, tangible_assets_1q NUMERIC, tangible_assets_0q NUMERIC,

    depreciable_assets_5q NUMERIC, depreciable_assets_4q NUMERIC, depreciable_assets_3q NUMERIC,
    depreciable_assets_2q NUMERIC, depreciable_assets_1q NUMERIC, depreciable_assets_0q NUMERIC,

    land_5q NUMERIC, land_4q NUMERIC, land_3q NUMERIC,
    land_2q NUMERIC, land_1q NUMERIC, land_0q NUMERIC,

    investment_securities_5q NUMERIC, investment_securities_4q NUMERIC, investment_securities_3q NUMERIC,
    investment_securities_2q NUMERIC, investment_securities_1q NUMERIC, investment_securities_0q NUMERIC,

    total_assets_5q NUMERIC, total_assets_4q NUMERIC, total_assets_3q NUMERIC,
    total_assets_2q NUMERIC, total_assets_1q NUMERIC, total_assets_0q NUMERIC,

    trade_payables_5q NUMERIC, trade_payables_4q NUMERIC, trade_payables_3q NUMERIC,
    trade_payables_2q NUMERIC, trade_payables_1q NUMERIC, trade_payables_0q NUMERIC,

    current_liabilities_5q NUMERIC, current_liabilities_4q NUMERIC, current_liabilities_3q NUMERIC,
    current_liabilities_2q NUMERIC, current_liabilities_1q NUMERIC, current_liabilities_0q NUMERIC,

    short_term_debt_5q NUMERIC, short_term_debt_4q NUMERIC, short_term_debt_3q NUMERIC,
    short_term_debt_2q NUMERIC, short_term_debt_1q NUMERIC, short_term_debt_0q NUMERIC,

    fixed_liabilities_5q NUMERIC, fixed_liabilities_4q NUMERIC, fixed_liabilities_3q NUMERIC,
    fixed_liabilities_2q NUMERIC, fixed_liabilities_1q NUMERIC, fixed_liabilities_0q NUMERIC,

    long_term_debt_5q NUMERIC, long_term_debt_4q NUMERIC, long_term_debt_3q NUMERIC,
    long_term_debt_2q NUMERIC, long_term_debt_1q NUMERIC, long_term_debt_0q NUMERIC,

    total_debt_5q NUMERIC, total_debt_4q NUMERIC, total_debt_3q NUMERIC,
    total_debt_2q NUMERIC, total_debt_1q NUMERIC, total_debt_0q NUMERIC,

    total_liabilities_5q NUMERIC, total_liabilities_4q NUMERIC, total_liabilities_3q NUMERIC,
    total_liabilities_2q NUMERIC, total_liabilities_1q NUMERIC, total_liabilities_0q NUMERIC,

    net_assets_5q NUMERIC, net_assets_4q NUMERIC, net_assets_3q NUMERIC,
    net_assets_2q NUMERIC, net_assets_1q NUMERIC, net_assets_0q NUMERIC,

    shareholders_equity_5q NUMERIC, shareholders_equity_4q NUMERIC, shareholders_equity_3q NUMERIC,
    shareholders_equity_2q NUMERIC, shareholders_equity_1q NUMERIC, shareholders_equity_0q NUMERIC,

    minority_interests_5q NUMERIC, minority_interests_4q NUMERIC, minority_interests_3q NUMERIC,
    minority_interests_2q NUMERIC, minority_interests_1q NUMERIC, minority_interests_0q NUMERIC,

    land_revaluation_5q NUMERIC, land_revaluation_4q NUMERIC, land_revaluation_3q NUMERIC,
    land_revaluation_2q NUMERIC, land_revaluation_1q NUMERIC, land_revaluation_0q NUMERIC,

    securities_valuation_5q NUMERIC, securities_valuation_4q NUMERIC, securities_valuation_3q NUMERIC,
    securities_valuation_2q NUMERIC, securities_valuation_1q NUMERIC, securities_valuation_0q NUMERIC,

    forex_translation_5q NUMERIC, forex_translation_4q NUMERIC, forex_translation_3q NUMERIC,
    forex_translation_2q NUMERIC, forex_translation_1q NUMERIC, forex_translation_0q NUMERIC,

    deferred_hedge_5q NUMERIC, deferred_hedge_4q NUMERIC, deferred_hedge_3q NUMERIC,
    deferred_hedge_2q NUMERIC, deferred_hedge_1q NUMERIC, deferred_hedge_0q NUMERIC,

    -- Date columns (147-152)
    fiscal_year_end_5q DATE, fiscal_year_end_4q DATE, fiscal_year_end_3q DATE,
    fiscal_year_end_2q DATE, fiscal_year_end_1q DATE, fiscal_year_end_0q DATE,

    -- Goodwill (153-158)
    goodwill_5q NUMERIC, goodwill_4q NUMERIC, goodwill_3q NUMERIC,
    goodwill_2q NUMERIC, goodwill_1q NUMERIC, goodwill_0q NUMERIC,

    -- Year-Month (159-164)
    yyyymm_5q VARCHAR(6), yyyymm_4q VARCHAR(6), yyyymm_3q VARCHAR(6),
    yyyymm_2q VARCHAR(6), yyyymm_1q VARCHAR(6), yyyymm_0q VARCHAR(6),

    -- Tax rates (165-169)
    tax_rate_5q NUMERIC, tax_rate_4q NUMERIC, tax_rate_3q NUMERIC,
    tax_rate_2q NUMERIC, tax_rate_1q NUMERIC,

    -- NOPAT (170-174)
    nopat_4q NUMERIC, nopat_3q NUMERIC, nopat_2q NUMERIC,
    nopat_1q NUMERIC, nopat_0q NUMERIC,

    -- Calculated metrics (175-245)
    excess_cash_5q NUMERIC, excess_cash_4q NUMERIC, excess_cash_3q NUMERIC,
    excess_cash_2q NUMERIC, excess_cash_1q NUMERIC, excess_cash_0q NUMERIC,

    non_operating_assets_5q NUMERIC, non_operating_assets_4q NUMERIC, non_operating_assets_3q NUMERIC,
    non_operating_assets_2q NUMERIC, non_operating_assets_1q NUMERIC, non_operating_assets_0q NUMERIC,

    non_debt_current_liab_5q NUMERIC, non_debt_current_liab_4q NUMERIC, non_debt_current_liab_3q NUMERIC,
    non_debt_current_liab_2q NUMERIC, non_debt_current_liab_1q NUMERIC, non_debt_current_liab_0q NUMERIC,

    invested_capital_5q NUMERIC, invested_capital_4q NUMERIC, invested_capital_3q NUMERIC,
    invested_capital_2q NUMERIC, invested_capital_1q NUMERIC, invested_capital_0q NUMERIC,

    roic_4q NUMERIC, roic_3q NUMERIC, roic_2q NUMERIC,
    roic_1q NUMERIC, roic_0q NUMERIC, roic_plus1 NUMERIC,

    roic_max NUMERIC, max_minus_roic NUMERIC,

    adjustment_5q NUMERIC, adjustment_4q NUMERIC, adjustment_3q NUMERIC,
    adjustment_2q NUMERIC, adjustment_1q NUMERIC, adjustment_0q NUMERIC,

    ic_5q NUMERIC, ic_4q NUMERIC, ic_3q NUMERIC,
    ic_2q NUMERIC, ic_1q NUMERIC, ic_0q NUMERIC,

    nw_5q NUMERIC, nw_4q NUMERIC, nw_3q NUMERIC,
    nw_2q NUMERIC, nw_1q NUMERIC, nw_0q NUMERIC,

    gw_5q NUMERIC, gw_4q NUMERIC, gw_3q NUMERIC,
    gw_2q NUMERIC, gw_1q NUMERIC, gw_0q NUMERIC,

    sales_4q NUMERIC, sales_3q NUMERIC, sales_2q NUMERIC,
    sales_1q NUMERIC, sales_0q NUMERIC, sales_plus1 NUMERIC,

    avg_4qtr_ic_sales_plus1 NUMERIC,
    avg_4qtr_nw_sales_plus1 NUMERIC,
    avg_4qtr_gw_sales_plus1 NUMERIC,

    test NUMERIC, test1 NUMERIC, test2 NUMERIC, test3 NUMERIC,
    check_flag NUMERIC, wacc8_jpr_num NUMERIC,

    -- Metadata
    data_date DATE NOT NULL,  -- From trading!D2
    import_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Constraints
    CONSTRAINT unique_quarterly_company_date UNIQUE (securities_code, data_date)
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_qrd_securities_code ON excel.quarterly_roic_data(securities_code);
CREATE INDEX IF NOT EXISTS idx_qrd_data_date ON excel.quarterly_roic_data(data_date);
CREATE INDEX IF NOT EXISTS idx_qrd_company_name ON excel.quarterly_roic_data(company_name_jp);
CREATE INDEX IF NOT EXISTS idx_qrd_roic_0q ON excel.quarterly_roic_data(roic_0q);
CREATE INDEX IF NOT EXISTS idx_qrd_sales_0q ON excel.quarterly_roic_data(sales_0q);

-- Create history table with same structure
CREATE TABLE IF NOT EXISTS excel.quarterly_roic_history (
    -- History tracking
    history_id SERIAL PRIMARY KEY,
    snapshot_date DATE NOT NULL,  -- From trading!D2

    -- All columns from main table (same structure)
    securities_code VARCHAR(10) NOT NULL,
    company_name_jp VARCHAR(500),

    -- All 243 data columns (same as main table)
    cash_deposits_5q NUMERIC, cash_deposits_4q NUMERIC, cash_deposits_3q NUMERIC,
    cash_deposits_2q NUMERIC, cash_deposits_1q NUMERIC, cash_deposits_0q NUMERIC,

    short_term_securities_5q NUMERIC, short_term_securities_4q NUMERIC, short_term_securities_3q NUMERIC,
    short_term_securities_2q NUMERIC, short_term_securities_1q NUMERIC, short_term_securities_0q NUMERIC,

    trade_receivables_5q NUMERIC, trade_receivables_4q NUMERIC, trade_receivables_3q NUMERIC,
    trade_receivables_2q NUMERIC, trade_receivables_1q NUMERIC, trade_receivables_0q NUMERIC,

    inventory_5q NUMERIC, inventory_4q NUMERIC, inventory_3q NUMERIC,
    inventory_2q NUMERIC, inventory_1q NUMERIC, inventory_0q NUMERIC,

    current_assets_5q NUMERIC, current_assets_4q NUMERIC, current_assets_3q NUMERIC,
    current_assets_2q NUMERIC, current_assets_1q NUMERIC, current_assets_0q NUMERIC,

    tangible_assets_5q NUMERIC, tangible_assets_4q NUMERIC, tangible_assets_3q NUMERIC,
    tangible_assets_2q NUMERIC, tangible_assets_1q NUMERIC, tangible_assets_0q NUMERIC,

    depreciable_assets_5q NUMERIC, depreciable_assets_4q NUMERIC, depreciable_assets_3q NUMERIC,
    depreciable_assets_2q NUMERIC, depreciable_assets_1q NUMERIC, depreciable_assets_0q NUMERIC,

    land_5q NUMERIC, land_4q NUMERIC, land_3q NUMERIC,
    land_2q NUMERIC, land_1q NUMERIC, land_0q NUMERIC,

    investment_securities_5q NUMERIC, investment_securities_4q NUMERIC, investment_securities_3q NUMERIC,
    investment_securities_2q NUMERIC, investment_securities_1q NUMERIC, investment_securities_0q NUMERIC,

    total_assets_5q NUMERIC, total_assets_4q NUMERIC, total_assets_3q NUMERIC,
    total_assets_2q NUMERIC, total_assets_1q NUMERIC, total_assets_0q NUMERIC,

    trade_payables_5q NUMERIC, trade_payables_4q NUMERIC, trade_payables_3q NUMERIC,
    trade_payables_2q NUMERIC, trade_payables_1q NUMERIC, trade_payables_0q NUMERIC,

    current_liabilities_5q NUMERIC, current_liabilities_4q NUMERIC, current_liabilities_3q NUMERIC,
    current_liabilities_2q NUMERIC, current_liabilities_1q NUMERIC, current_liabilities_0q NUMERIC,

    short_term_debt_5q NUMERIC, short_term_debt_4q NUMERIC, short_term_debt_3q NUMERIC,
    short_term_debt_2q NUMERIC, short_term_debt_1q NUMERIC, short_term_debt_0q NUMERIC,

    fixed_liabilities_5q NUMERIC, fixed_liabilities_4q NUMERIC, fixed_liabilities_3q NUMERIC,
    fixed_liabilities_2q NUMERIC, fixed_liabilities_1q NUMERIC, fixed_liabilities_0q NUMERIC,

    long_term_debt_5q NUMERIC, long_term_debt_4q NUMERIC, long_term_debt_3q NUMERIC,
    long_term_debt_2q NUMERIC, long_term_debt_1q NUMERIC, long_term_debt_0q NUMERIC,

    total_debt_5q NUMERIC, total_debt_4q NUMERIC, total_debt_3q NUMERIC,
    total_debt_2q NUMERIC, total_debt_1q NUMERIC, total_debt_0q NUMERIC,

    total_liabilities_5q NUMERIC, total_liabilities_4q NUMERIC, total_liabilities_3q NUMERIC,
    total_liabilities_2q NUMERIC, total_liabilities_1q NUMERIC, total_liabilities_0q NUMERIC,

    net_assets_5q NUMERIC, net_assets_4q NUMERIC, net_assets_3q NUMERIC,
    net_assets_2q NUMERIC, net_assets_1q NUMERIC, net_assets_0q NUMERIC,

    shareholders_equity_5q NUMERIC, shareholders_equity_4q NUMERIC, shareholders_equity_3q NUMERIC,
    shareholders_equity_2q NUMERIC, shareholders_equity_1q NUMERIC, shareholders_equity_0q NUMERIC,

    minority_interests_5q NUMERIC, minority_interests_4q NUMERIC, minority_interests_3q NUMERIC,
    minority_interests_2q NUMERIC, minority_interests_1q NUMERIC, minority_interests_0q NUMERIC,

    land_revaluation_5q NUMERIC, land_revaluation_4q NUMERIC, land_revaluation_3q NUMERIC,
    land_revaluation_2q NUMERIC, land_revaluation_1q NUMERIC, land_revaluation_0q NUMERIC,

    securities_valuation_5q NUMERIC, securities_valuation_4q NUMERIC, securities_valuation_3q NUMERIC,
    securities_valuation_2q NUMERIC, securities_valuation_1q NUMERIC, securities_valuation_0q NUMERIC,

    forex_translation_5q NUMERIC, forex_translation_4q NUMERIC, forex_translation_3q NUMERIC,
    forex_translation_2q NUMERIC, forex_translation_1q NUMERIC, forex_translation_0q NUMERIC,

    deferred_hedge_5q NUMERIC, deferred_hedge_4q NUMERIC, deferred_hedge_3q NUMERIC,
    deferred_hedge_2q NUMERIC, deferred_hedge_1q NUMERIC, deferred_hedge_0q NUMERIC,

    fiscal_year_end_5q DATE, fiscal_year_end_4q DATE, fiscal_year_end_3q DATE,
    fiscal_year_end_2q DATE, fiscal_year_end_1q DATE, fiscal_year_end_0q DATE,

    goodwill_5q NUMERIC, goodwill_4q NUMERIC, goodwill_3q NUMERIC,
    goodwill_2q NUMERIC, goodwill_1q NUMERIC, goodwill_0q NUMERIC,

    yyyymm_5q VARCHAR(6), yyyymm_4q VARCHAR(6), yyyymm_3q VARCHAR(6),
    yyyymm_2q VARCHAR(6), yyyymm_1q VARCHAR(6), yyyymm_0q VARCHAR(6),

    tax_rate_5q NUMERIC, tax_rate_4q NUMERIC, tax_rate_3q NUMERIC,
    tax_rate_2q NUMERIC, tax_rate_1q NUMERIC,

    nopat_4q NUMERIC, nopat_3q NUMERIC, nopat_2q NUMERIC,
    nopat_1q NUMERIC, nopat_0q NUMERIC,

    excess_cash_5q NUMERIC, excess_cash_4q NUMERIC, excess_cash_3q NUMERIC,
    excess_cash_2q NUMERIC, excess_cash_1q NUMERIC, excess_cash_0q NUMERIC,

    non_operating_assets_5q NUMERIC, non_operating_assets_4q NUMERIC, non_operating_assets_3q NUMERIC,
    non_operating_assets_2q NUMERIC, non_operating_assets_1q NUMERIC, non_operating_assets_0q NUMERIC,

    non_debt_current_liab_5q NUMERIC, non_debt_current_liab_4q NUMERIC, non_debt_current_liab_3q NUMERIC,
    non_debt_current_liab_2q NUMERIC, non_debt_current_liab_1q NUMERIC, non_debt_current_liab_0q NUMERIC,

    invested_capital_5q NUMERIC, invested_capital_4q NUMERIC, invested_capital_3q NUMERIC,
    invested_capital_2q NUMERIC, invested_capital_1q NUMERIC, invested_capital_0q NUMERIC,

    roic_4q NUMERIC, roic_3q NUMERIC, roic_2q NUMERIC,
    roic_1q NUMERIC, roic_0q NUMERIC, roic_plus1 NUMERIC,

    roic_max NUMERIC, max_minus_roic NUMERIC,

    adjustment_5q NUMERIC, adjustment_4q NUMERIC, adjustment_3q NUMERIC,
    adjustment_2q NUMERIC, adjustment_1q NUMERIC, adjustment_0q NUMERIC,

    ic_5q NUMERIC, ic_4q NUMERIC, ic_3q NUMERIC,
    ic_2q NUMERIC, ic_1q NUMERIC, ic_0q NUMERIC,

    nw_5q NUMERIC, nw_4q NUMERIC, nw_3q NUMERIC,
    nw_2q NUMERIC, nw_1q NUMERIC, nw_0q NUMERIC,

    gw_5q NUMERIC, gw_4q NUMERIC, gw_3q NUMERIC,
    gw_2q NUMERIC, gw_1q NUMERIC, gw_0q NUMERIC,

    sales_4q NUMERIC, sales_3q NUMERIC, sales_2q NUMERIC,
    sales_1q NUMERIC, sales_0q NUMERIC, sales_plus1 NUMERIC,

    avg_4qtr_ic_sales_plus1 NUMERIC,
    avg_4qtr_nw_sales_plus1 NUMERIC,
    avg_4qtr_gw_sales_plus1 NUMERIC,

    test NUMERIC, test1 NUMERIC, test2 NUMERIC, test3 NUMERIC,
    check_flag NUMERIC, wacc8_jpr_num NUMERIC,

    -- Import metadata
    import_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Constraint
    CONSTRAINT unique_qrh_company_date UNIQUE (securities_code, snapshot_date)
);

-- Create indexes for history table
CREATE INDEX IF NOT EXISTS idx_qrh_securities_code ON excel.quarterly_roic_history(securities_code);
CREATE INDEX IF NOT EXISTS idx_qrh_snapshot_date ON excel.quarterly_roic_history(snapshot_date);

-- Create a function to query using Japanese column names
CREATE OR REPLACE FUNCTION excel.query_by_japanese(
    jp_column_name TEXT,
    table_name_param TEXT DEFAULT 'quarterly_roic_data'
)
RETURNS TEXT AS $$
DECLARE
    en_column_name TEXT;
BEGIN
    SELECT column_name_en INTO en_column_name
    FROM excel.column_mapping
    WHERE column_name_jp = jp_column_name
    AND table_name = table_name_param;

    RETURN en_column_name;
END;
$$ LANGUAGE plpgsql;

-- Create view for easy Japanese querying
CREATE OR REPLACE VIEW excel.v_quarterly_roic_japanese AS
SELECT
    securities_code as "code",
    company_name_jp as "日本語名称",
    cash_deposits_0q as "0期前現預金",
    trade_receivables_0q as "0期前売上債権",
    inventory_0q as "0期前棚卸資産",
    current_assets_0q as "0期前流動資産",
    total_assets_0q as "0期前総資産",
    current_liabilities_0q as "0期前流動負債",
    total_liabilities_0q as "0期前負債合計",
    net_assets_0q as "0期前純資産",
    sales_0q as "売上高-0",
    roic_0q as "ROIC-0",
    nopat_0q as "NOPAT-0",
    invested_capital_0q as "投下資本-0",
    data_date as "データ日付"
FROM excel.quarterly_roic_data;

-- Add table comments
COMMENT ON TABLE excel.quarterly_roic_data IS 'Quarterly ROIC and financial metrics from GCC9BOX.xlsm ROIC_P__2__QTR_org sheet (245 columns)';
COMMENT ON TABLE excel.quarterly_roic_history IS 'Historical snapshots of quarterly ROIC data with timestamp from trading!D2';
COMMENT ON TABLE excel.column_mapping IS 'Japanese-English column name mappings for bilingual SQL queries';

-- Grant permissions
GRANT SELECT ON ALL TABLES IN SCHEMA excel TO PUBLIC;
GRANT ALL ON ALL TABLES IN SCHEMA excel TO postgres;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA excel TO postgres;