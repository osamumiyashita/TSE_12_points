-- PL and BS data for company 2164 (FY ending 2025-08-31)
-- Export-ready query for Google Sheets

SELECT
    em.securities_code,
    em.company_name_jp,
    em.fiscal_year_end,
    fr.element_id,
    fr.element_name_jp,
    fr.period_type,
    fr.period_label_jp,
    fr.value,
    fr.unit_ref,
    fr.decimals,
    CASE
        -- Profit & Loss Categories
        WHEN fr.element_id LIKE '%NetSales%' OR fr.element_id LIKE '%Revenue%' THEN '1_PL_Revenue'
        WHEN fr.element_id LIKE '%CostOfSales%' OR fr.element_id LIKE '%CostOfGoods%' THEN '2_PL_CostOfSales'
        WHEN fr.element_id LIKE '%GrossProfit%' THEN '3_PL_GrossProfit'
        WHEN fr.element_id LIKE '%SellingGeneral%' THEN '4_PL_SGA'
        WHEN fr.element_id LIKE '%OperatingIncome%' OR fr.element_id LIKE '%OperatingProfit%' THEN '5_PL_OperatingProfit'
        WHEN fr.element_id LIKE '%OrdinaryIncome%' OR fr.element_id LIKE '%OrdinaryProfit%' THEN '6_PL_OrdinaryIncome'
        WHEN fr.element_id LIKE '%ProfitLoss%' OR fr.element_id LIKE '%NetIncome%' THEN '7_PL_NetIncome'

        -- Balance Sheet - Assets
        WHEN fr.element_id LIKE '%TotalAssets%' THEN 'A1_BS_TotalAssets'
        WHEN fr.element_id LIKE '%CurrentAssets%' THEN 'A2_BS_CurrentAssets'
        WHEN fr.element_id LIKE '%NoncurrentAssets%' THEN 'A3_BS_NoncurrentAssets'
        WHEN fr.element_id LIKE '%Cash%' THEN 'A4_BS_Cash'
        WHEN fr.element_id LIKE '%Receivable%' THEN 'A5_BS_Receivables'
        WHEN fr.element_id LIKE '%Inventor%' THEN 'A6_BS_Inventory'

        -- Balance Sheet - Liabilities
        WHEN fr.element_id LIKE '%TotalLiabilities%' THEN 'L1_BS_TotalLiabilities'
        WHEN fr.element_id LIKE '%CurrentLiabilities%' THEN 'L2_BS_CurrentLiabilities'
        WHEN fr.element_id LIKE '%NoncurrentLiabilities%' THEN 'L3_BS_NoncurrentLiabilities'

        -- Balance Sheet - Equity
        WHEN fr.element_id LIKE '%NetAssets%' OR fr.element_id LIKE '%Equity%' THEN 'E1_BS_NetAssets'
        WHEN fr.element_id LIKE '%CapitalStock%' THEN 'E2_BS_CapitalStock'
        WHEN fr.element_id LIKE '%RetainedEarnings%' THEN 'E3_BS_RetainedEarnings'

        ELSE 'Z_Other'
    END as statement_category
FROM public.financial_reports fr
JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
WHERE em.securities_code = '2164'
  AND fr.value IS NOT NULL
  AND fr.value != ''
ORDER BY statement_category, fr.element_id, fr.period_type
