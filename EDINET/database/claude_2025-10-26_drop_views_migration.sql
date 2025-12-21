-- Migration: Drop unnecessary EDINET views
-- Created: 2025-10-26
-- Description: Removes all views from edinet schema as they are not necessary

-- Set character encoding
SET client_encoding = 'UTF8';

-- Drop views in reverse dependency order
DROP VIEW IF EXISTS edinet.profit_summary;
DROP VIEW IF EXISTS edinet.net_sales_summary;
DROP VIEW IF EXISTS edinet.latest_financial_summary;

-- Verify views are dropped
DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.views
        WHERE table_schema = 'edinet'
        AND table_name IN ('latest_financial_summary', 'net_sales_summary', 'profit_summary')
    ) THEN
        RAISE NOTICE 'WARNING: Some views still exist in edinet schema';
    ELSE
        RAISE NOTICE 'SUCCESS: All views have been dropped from edinet schema';
    END IF;
END $$;
