-- SQL to retrieve Profit & Loss (PL) and Balance Sheet (BS) data
-- Company Code: 2164
-- Fiscal Year Ending: 2025-08-31

-- ==============================================================
-- PART 1: Check if data exists for company 2164
-- ==============================================================

-- Check company information
SELECT DISTINCT
    doc_id,
    edinet_code,
    sec_code,
    jcn,
    filer_name,
    period_end,
    current_period_end_date
FROM public.edinet_master
WHERE sec_code = '2164'
ORDER BY current_period_end_date DESC
LIMIT 10;

-- ==============================================================
-- PART 2: Profit & Loss Statement (損益計算書) Elements
-- ==============================================================

-- Common P/L elements for company 2164, FY ending 2025-08-31
SELECT
    element_id,
    element_name_jp,
    period_type,
    period_label_jp,
    value,
    unit_ref,
    decimals
FROM public.financial_reports fr
WHERE EXISTS (
    SELECT 1 FROM public.edinet_master em
    WHERE em.edinet_code = fr.edinet_code
    AND em.sec_code = '2164'
    AND em.current_period_end_date = '2025-08-31'
    AND em.edinet_code = fr.edinet_code
)
AND element_id IN (
    -- Revenue/Sales
    'jppfs_cor:NetSales',
    'jpcrp_cor:RevenueIFRSSummaryOfBusinessResults',
    'jppfs_cor:OperatingRevenue',

    -- Cost of Sales
    'jppfs_cor:CostOfSales',
    'jppfs_cor:CostOfGoodsSold',

    -- Gross Profit
    'jppfs_cor:GrossProfit',
    'jppfs_cor:GrossProfitLoss',

    -- Operating Profit
    'jppfs_cor:OperatingIncome',
    'jppfs_cor:OperatingProfit',
    'jpcrp_cor:OperatingProfitIFRSSummaryOfBusinessResults',

    -- Ordinary Income (Japanese GAAP)
    'jppfs_cor:OrdinaryIncome',
    'jppfs_cor:OrdinaryProfit',

    -- Net Income
    'jppfs_cor:ProfitLoss',
    'jppfs_cor:NetIncome',
    'jppfs_cor:ProfitLossAttributableToOwnersOfParent',
    'jpcrp_cor:ProfitLossAttributableToOwnersOfParentIFRSSummaryOfBusinessResults',

    -- SG&A
    'jppfs_cor:SellingGeneralAndAdministrativeExpenses',

    -- Other Income/Expenses
    'jppfs_cor:NonOperatingIncome',
    'jppfs_cor:NonOperatingExpenses',
    'jppfs_cor:ExtraordinaryIncome',
    'jppfs_cor:ExtraordinaryLoss'
)
ORDER BY element_id, period_type;

-- ==============================================================
-- PART 3: Balance Sheet (貸借対照表) Elements
-- ==============================================================

-- Common B/S elements for company 2164, FY ending 2025-08-31
SELECT
    element_id,
    element_name_jp,
    period_type,
    period_label_jp,
    value,
    unit_ref,
    decimals
FROM public.financial_reports fr
WHERE EXISTS (
    SELECT 1 FROM public.edinet_master em
    WHERE em.edinet_code = fr.edinet_code
    AND em.sec_code = '2164'
    AND em.current_period_end_date = '2025-08-31'
    AND em.edinet_code = fr.edinet_code
)
AND element_id IN (
    -- Assets
    'jppfs_cor:TotalAssets',
    'jpcrp_cor:TotalAssetsIFRSSummaryOfBusinessResults',
    'jppfs_cor:CurrentAssets',
    'jppfs_cor:NoncurrentAssets',
    'jppfs_cor:CashAndDeposits',
    'jppfs_cor:NotesAndAccountsReceivableTrade',
    'jppfs_cor:Inventory',
    'jppfs_cor:PropertyPlantAndEquipment',

    -- Liabilities
    'jppfs_cor:TotalLiabilities',
    'jppfs_cor:CurrentLiabilities',
    'jppfs_cor:NoncurrentLiabilities',
    'jppfs_cor:ShortTermBorrowings',
    'jppfs_cor:LongTermBorrowings',
    'jppfs_cor:NotesAndAccountsPayableTrade',

    -- Net Assets / Equity
    'jppfs_cor:NetAssets',
    'jppfs_cor:TotalNetAssets',
    'jpcrp_cor:EquityAttributableToOwnersOfParentIFRSSummaryOfBusinessResults',
    'jppfs_cor:ShareholdersEquity',
    'jppfs_cor:CapitalStock',
    'jppfs_cor:RetainedEarnings'
)
ORDER BY element_id, period_type;

-- ==============================================================
-- PART 4: Alternative approach - Get ALL financial data for 2164
-- ==============================================================

-- If specific elements don't match, this will show all available data
SELECT
    em.sec_code,
    em.filer_name,
    em.current_period_end_date as fiscal_year_end,
    fr.element_id,
    fr.element_name_jp,
    fr.period_type,
    fr.value,
    fr.unit_ref
FROM public.financial_reports fr
JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
WHERE em.sec_code = '2164'
AND em.current_period_end_date = '2025-08-31'
AND fr.value IS NOT NULL
AND fr.value != ''
ORDER BY fr.element_id
LIMIT 500;

-- ==============================================================
-- PART 5: Summary query for key financial metrics
-- ==============================================================

-- This creates a pivot-style view of key metrics
WITH financial_data AS (
    SELECT
        em.sec_code,
        em.filer_name,
        em.current_period_end_date,
        fr.element_id,
        fr.element_name_jp,
        fr.value,
        fr.unit_ref,
        CASE
            WHEN fr.element_id LIKE '%NetSales%' THEN 'Revenue'
            WHEN fr.element_id LIKE '%OperatingIncome%' OR fr.element_id LIKE '%OperatingProfit%' THEN 'Operating Profit'
            WHEN fr.element_id LIKE '%OrdinaryIncome%' THEN 'Ordinary Income'
            WHEN fr.element_id LIKE '%ProfitLoss%' AND fr.element_id LIKE '%AttributableToOwnersOfParent%' THEN 'Net Income'
            WHEN fr.element_id LIKE '%TotalAssets%' THEN 'Total Assets'
            WHEN fr.element_id LIKE '%NetAssets%' OR fr.element_id LIKE '%Equity%' THEN 'Net Assets'
            ELSE 'Other'
        END as metric_category
    FROM public.financial_reports fr
    JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
    WHERE em.sec_code = '2164'
    AND em.current_period_end_date = '2025-08-31'
)
SELECT
    sec_code,
    filer_name,
    current_period_end_date as fiscal_year_end,
    metric_category,
    element_name_jp,
    value,
    unit_ref
FROM financial_data
WHERE metric_category != 'Other'
ORDER BY
    CASE metric_category
        WHEN 'Revenue' THEN 1
        WHEN 'Operating Profit' THEN 2
        WHEN 'Ordinary Income' THEN 3
        WHEN 'Net Income' THEN 4
        WHEN 'Total Assets' THEN 5
        WHEN 'Net Assets' THEN 6
    END,
    element_name_jp;
