-- Create VIEW for specific financial items
-- Schema: EDINET_CODE, Securities_Code, Company_Name_JP, Item_Name_JP, Item_Name_EN, Value

CREATE OR REPLACE VIEW public.v_specific_financial_items AS
WITH specific_item_mapping AS (
    SELECT
        -- Item mapping with Japanese and English names
        fr.edinet_code,
        em.securities_code,
        em.company_name_jp,

        -- Map element_id to standardized item names
        CASE
            -- 現預金 (Cash and Deposits)
            WHEN fr.element_id LIKE '%CashAndDeposits%'
                OR fr.element_id LIKE '%CashAndCashEquivalents%'
                THEN '現預金'

            -- 短期有価証券 (Short-term Securities)
            WHEN fr.element_id LIKE '%ShortTermInvestmentSecurities%'
                OR fr.element_id LIKE '%MarketableSecurities%'
                OR (fr.element_id LIKE '%Securities%' AND fr.element_id LIKE '%ShortTerm%')
                THEN '短期有価証券'

            -- その他流動資産 (Other Current Assets)
            WHEN fr.element_id LIKE '%OtherCurrentAssets%'
                THEN 'その他流動資産'

            -- 有形固定資産 (Property, Plant and Equipment)
            WHEN fr.element_id LIKE '%PropertyPlantAndEquipment%'
                OR fr.element_id LIKE '%TangibleAssets%'
                THEN '有形固定資産'

            -- のれん (Goodwill)
            WHEN fr.element_id LIKE '%Goodwill%'
                THEN 'のれん'

            -- 投資有価証券 (Investment Securities excluding affiliates)
            WHEN fr.element_id LIKE '%InvestmentSecurities%'
                AND fr.element_id NOT LIKE '%Affiliates%'
                AND fr.element_id NOT LIKE '%Subsidiaries%'
                THEN '関係会社の投資を除く投資有価証券'

            -- その他資産 (Other Assets)
            WHEN fr.element_id LIKE '%OtherAssets%'
                AND fr.element_id NOT LIKE '%Current%'
                THEN 'その他資産'

            -- 有利子負債以外の流動負債 (Current Liabilities excluding interest-bearing debt)
            WHEN (fr.element_id LIKE '%CurrentLiabilities%'
                OR fr.element_id LIKE '%AccountsPayable%'
                OR fr.element_id LIKE '%AccruedExpenses%')
                AND fr.element_id NOT LIKE '%Borrowing%'
                AND fr.element_id NOT LIKE '%Debt%'
                AND fr.element_id NOT LIKE '%Loan%'
                THEN '有利子負債以外の流動負債'

            -- 為替換算勘定 (Foreign Currency Translation Adjustment)
            WHEN fr.element_id LIKE '%ForeignCurrencyTranslation%'
                OR fr.element_id LIKE '%CurrencyTranslation%'
                THEN '為替換算勘定'

            -- ヘッジ損益 (Hedge Gain/Loss)
            WHEN fr.element_id LIKE '%Hedge%'
                AND (fr.element_id LIKE '%Gain%' OR fr.element_id LIKE '%Loss%')
                THEN 'ヘッジ損益'

            -- 土地再評価額 (Land Revaluation)
            WHEN fr.element_id LIKE '%LandRevaluation%'
                OR (fr.element_id LIKE '%Land%' AND fr.element_id LIKE '%Revaluation%')
                THEN '土地再評価額'

            ELSE NULL
        END as item_name_jp,

        -- English names for each item
        CASE
            WHEN fr.element_id LIKE '%CashAndDeposits%'
                OR fr.element_id LIKE '%CashAndCashEquivalents%'
                THEN 'Cash and Deposits'

            WHEN fr.element_id LIKE '%ShortTermInvestmentSecurities%'
                OR fr.element_id LIKE '%MarketableSecurities%'
                OR (fr.element_id LIKE '%Securities%' AND fr.element_id LIKE '%ShortTerm%')
                THEN 'Short-term Securities'

            WHEN fr.element_id LIKE '%OtherCurrentAssets%'
                THEN 'Other Current Assets'

            WHEN fr.element_id LIKE '%PropertyPlantAndEquipment%'
                OR fr.element_id LIKE '%TangibleAssets%'
                THEN 'Property, Plant and Equipment'

            WHEN fr.element_id LIKE '%Goodwill%'
                THEN 'Goodwill'

            WHEN fr.element_id LIKE '%InvestmentSecurities%'
                AND fr.element_id NOT LIKE '%Affiliates%'
                AND fr.element_id NOT LIKE '%Subsidiaries%'
                THEN 'Investment Securities (excluding affiliates)'

            WHEN fr.element_id LIKE '%OtherAssets%'
                AND fr.element_id NOT LIKE '%Current%'
                THEN 'Other Assets'

            WHEN (fr.element_id LIKE '%CurrentLiabilities%'
                OR fr.element_id LIKE '%AccountsPayable%'
                OR fr.element_id LIKE '%AccruedExpenses%')
                AND fr.element_id NOT LIKE '%Borrowing%'
                AND fr.element_id NOT LIKE '%Debt%'
                AND fr.element_id NOT LIKE '%Loan%'
                THEN 'Current Liabilities (excluding interest-bearing debt)'

            WHEN fr.element_id LIKE '%ForeignCurrencyTranslation%'
                OR fr.element_id LIKE '%CurrencyTranslation%'
                THEN 'Foreign Currency Translation Adjustment'

            WHEN fr.element_id LIKE '%Hedge%'
                AND (fr.element_id LIKE '%Gain%' OR fr.element_id LIKE '%Loss%')
                THEN 'Hedge Gain/Loss'

            WHEN fr.element_id LIKE '%LandRevaluation%'
                OR (fr.element_id LIKE '%Land%' AND fr.element_id LIKE '%Revaluation%')
                THEN 'Land Revaluation'

            ELSE NULL
        END as item_name_en,

        fr.value,
        fr.period_type,
        em.fiscal_year_end,
        fr.unit_ref

    FROM public.financial_reports fr
    JOIN public.edinet_master em ON em.edinet_code = fr.edinet_code
    WHERE fr.value IS NOT NULL
      AND fr.value <> ''
)
SELECT
    edinet_code AS "EDINET_CODE",
    securities_code AS "Securities_Code",
    company_name_jp AS "Company_Name_JP",
    item_name_jp AS "Item_Name_JP",
    item_name_en AS "Item_Name_EN",
    value AS "Value",
    period_type AS "Period_Type",
    fiscal_year_end AS "Fiscal_Year_End",
    unit_ref AS "Unit"
FROM specific_item_mapping
WHERE item_name_jp IS NOT NULL
ORDER BY securities_code, item_name_jp, period_type;

-- Add comment to the view
COMMENT ON VIEW public.v_specific_financial_items IS
'View containing 11 specific financial items:
1. 現預金 (Cash and Deposits)
2. 短期有価証券 (Short-term Securities)
3. その他流動資産 (Other Current Assets)
4. 有形固定資産 (Property, Plant and Equipment)
5. のれん (Goodwill)
6. 関係会社の投資を除く投資有価証券 (Investment Securities excluding affiliates)
7. その他資産 (Other Assets)
8. 有利子負債以外の流動負債 (Current Liabilities excluding interest-bearing debt)
9. 為替換算勘定 (Foreign Currency Translation Adjustment)
10. ヘッジ損益 (Hedge Gain/Loss)
11. 土地再評価額 (Land Revaluation)

Schema: EDINET_CODE, Securities_Code, Company_Name_JP, Item_Name_JP, Item_Name_EN, Value, Period_Type, Fiscal_Year_End, Unit
';

-- Query example for specific company (e.g., 2164)
-- SELECT * FROM public.v_specific_financial_items WHERE "Securities_Code" = '2164';

-- Query example for all companies, latest period only
-- SELECT * FROM public.v_specific_financial_items
-- WHERE "Period_Type" LIKE 'CurrentYear%'
-- ORDER BY "Securities_Code", "Item_Name_JP";
