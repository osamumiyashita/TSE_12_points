import pandas as pd
import numpy as np

class FinancialModel:
    def __init__(self):
        pass

    def calculate(self, inputs):
        """
        Calculates the financial projection based on inputs.
        
        inputs: dict containing:
            - year: str (e.g., '2025-03')
            - revenue: float
            - growthRate: float (decimal, e.g., 0.05)
            - opProfit: float
            - marginChange: float (decimal, e.g., 0.005)
            - ic: float
            - icRatio: float (decimal, e.g., 0.8)
            - icRatioChange: float (decimal, e.g., -0.01)
            - taxRate: float (decimal)
            - wacc: float (decimal)
            - shareIndex: float
            - marketCap: float
            - marketCapDate: str
            - perpetualGrowth: float (decimal)
            - bookValueEquity: float
        """
        
        # Initialize variables
        years = []
        prev_revenue = inputs['revenue']
        prev_ic = inputs['ic']
        # Initial margin based on input opProfit / revenue
        prev_op_margin = inputs['opProfit'] / inputs['revenue'] if inputs['revenue'] != 0 else 0
        prev_eva = 0
        
        # Parse start year/month
        try:
            start_year_str, start_month_str = inputs['year'].split('-')
            start_year = int(start_year_str)
            start_month = int(start_month_str)
        except:
            start_year = 2025
            start_month = 3

        # Projection loop (Year 0 to 10)
        # Year 0 is the base year (initial values)
        # But the JS logic seems to treat Year 0 as base and projects 10 years? 
        # Let's look at JS: for (let year = 0; year <= 10; year++)
        # Year 0: uses inputs directly.
        # Year 1+: calculates based on prev.
        
        for year in range(11): # 0 to 10
            y_data = {}
            y_data['year_index'] = year
            
            # Label
            current_proj_year = start_year + year
            y_data['year_label'] = f"FY{current_proj_year}.{str(start_month).zfill(2)}"
            
            if year == 0:
                y_data['revenue'] = inputs['revenue']
                y_data['ic_ratio'] = inputs['icRatio']
                y_data['op_margin'] = prev_op_margin
                y_data['eva_change'] = 0
            else:
                y_data['revenue'] = prev_revenue * (1 + inputs['growthRate'])
                if prev_revenue != 0:
                    y_data['ic_ratio'] = prev_ic / prev_revenue + inputs['icRatioChange']
                else:
                    y_data['ic_ratio'] = 0.0
                y_data['op_margin'] = prev_op_margin + inputs['marginChange']
            
            # Calculations
            y_data['ic'] = y_data['revenue'] * y_data['ic_ratio']
            y_data['op_profit'] = y_data['revenue'] * y_data['op_margin']
            y_data['nopat'] = y_data['op_profit'] * (1 - inputs['taxRate'])
            y_data['nopat_margin'] = y_data['nopat'] / y_data['revenue'] if y_data['revenue'] != 0 else 0
            y_data['roic'] = y_data['nopat'] / y_data['ic'] if y_data['ic'] != 0 else 0
            
            # Value Creation Rate = NOPAT Margin - (IC/S * WACC)
            y_data['value_creation_rate'] = y_data['nopat_margin'] - (y_data['ic_ratio'] * inputs['wacc'])
            
            y_data['eva'] = y_data['revenue'] * y_data['value_creation_rate']
            
            if year > 0:
                y_data['eva_change'] = y_data['eva'] - prev_eva
            
            y_data['pv_factor'] = (1 + inputs['wacc']) ** (-year)
            y_data['wacc'] = inputs['wacc']
            y_data['roic_wacc_spread'] = y_data['roic'] - inputs['wacc']
            y_data['roic_wacc_ratio'] = y_data['roic'] / inputs['wacc'] if inputs['wacc'] != 0 else 0
            
            if year == 0:
                y_data['pv_of_eva'] = y_data['eva'] / inputs['wacc'] if inputs['wacc'] != 0 else 0
                y_data['pv_of_eva_change'] = y_data['pv_of_eva'] # Special case for Year 0 in JS logic?
                # JS: y.pvOfEVAChange = y.pvOfEVA;
            else:
                y_data['pv_of_eva_change'] = (y_data['eva_change'] / inputs['wacc']) * y_data['pv_factor'] if inputs['wacc'] != 0 else 0
            
            years.append(y_data)
            
            # Update prev values for next iteration
            prev_revenue = y_data['revenue']
            prev_ic = y_data['ic']
            prev_op_margin = y_data['op_margin']
            prev_eva = y_data['eva']

        # Create DataFrame
        df = pd.DataFrame(years)
        
        # Valuation Summary Calculations
        # X1: Book Value Equity
        x1 = inputs['bookValueEquity']
        
        # X2: Excess Profit Value (PV of EVA at Year 0)
        x2 = years[0]['pv_of_eva']
        
        # X3-X12: Growth Value (Sum of PV of EVA Changes from Year 1 to 10)
        x3_x12_sum = sum(y['pv_of_eva_change'] for y in years[1:])
        
        # X12': Perpetual Growth Value
        x12_prime = 0
        if inputs['perpetualGrowth'] > 0:
            year10 = years[10]
            # Formula from JS: (Year10_EVA * g) / (WACC - g) * Year10_PV_Factor
            denominator = inputs['wacc'] - inputs['perpetualGrowth']
            if denominator != 0:
                x12_prime = (year10['eva'] * inputs['perpetualGrowth']) / denominator * year10['pv_factor']
        
        # X14: Shareholder Value
        x14 = x1 + x2 + x3_x12_sum + x12_prime
        
        # X16: Market Cap
        x16 = inputs['marketCap']
        
        # X15: Gap
        x15 = x16 - x14
        
        # Build x3_x12 list for waterfall chart
        x3_x12_list = [y['pv_of_eva_change'] for y in years[1:]]
        
        summary = {
            'x1': x1,
            'x2': x2,
            'x3_x12': x3_x12_list,  # Return as list for waterfall chart
            'x12_prime': x12_prime,
            'growth_value_total': x3_x12_sum + x12_prime,
            'x14': x14,
            'x15': x15,
            'x16': x16,
            'gap_percent': (x15 / x14 * 100) if x14 != 0 else 0
        }
        
        return df, summary

    def calculate_from_table(self, table_data, base_inputs):
        """
        Calculates the financial projection from table-based inputs.
        
        Args:
            table_data: DataFrame with columns:
                - 年度 (Fiscal Year)
                - 売上高 (百万円) (Revenue in millions)
                - NOPAT率 (%) (NOPAT Margin %)
                - IC/S比率 (%) (IC/S Ratio %) OR 投下資本 (百万円)
                - WACC (%) (Optional, overrides base_wacc)
            base_inputs: dict containing:
                - initial_year: str (e.g., '2025-03')
                - book_value_equity: float
                - market_cap: float
                - market_cap_date: str
                - perpetual_growth: float (decimal, e.g., 0.02)
                - share_index: float
                - tax_rate: float (decimal, e.g., 0.30)
        
        Returns:
            (df, summary): Same format as calculate()
        """
        
        # Initialize variables
        years = []
        prev_eva = 0
        
        # Parse start year/month
        try:
            start_year_str, start_month_str = base_inputs['initial_year'].split('-')
            start_year = int(start_year_str)
            start_month = int(start_month_str)
        except:
            start_year = 2025
            start_month = 3
        
        # Process each year from table (should be 11 rows: Year 0 to 10)
        for idx, row in table_data.iterrows():
            y_data = {}
            y_data['year_index'] = idx
            
            # Label
            current_proj_year = start_year + idx
            y_data['year_label'] = f"FY{current_proj_year}.{str(start_month).zfill(2)}"
            
            # Extract values from table (convert from display units to raw)
            y_data['revenue'] = row['売上高 (百万円)'] * 1_000_000  # Convert millions to yen
            # Extract values from table (convert from display units to raw)
            y_data['revenue'] = row['売上高 (百万円)'] * 1_000_000  # Convert millions to yen
            
            # IC Calculation Logic
            ic_input_mode = base_inputs.get('ic_input_mode', 'IC/S比率 (%)')
            
            if '投下資本 (百万円)' in row:
                # Amount Mode
                y_data['ic'] = row['投下資本 (百万円)'] * 1_000_000
                y_data['ic_ratio'] = y_data['ic'] / y_data['revenue'] if y_data['revenue'] != 0 else 0
            elif 'IC/S比率 (%)' in row:
                # Ratio Mode
                y_data['ic_ratio'] = row['IC/S比率 (%)'] / 100.0
                y_data['ic'] = y_data['revenue'] * y_data['ic_ratio']
            else:
                # Fallback
                y_data['ic_ratio'] = 0.8
                y_data['ic'] = y_data['revenue'] * y_data['ic_ratio']

            # WACC Logic
            if 'WACC (%)' in row:
                wacc = row['WACC (%)'] / 100.0
            else:
                wacc = base_inputs.get('base_wacc', 0.06)
            
            # Profit Calculation Logic
            # Check which column exists or use passed mode
            profit_input_mode = base_inputs.get('profit_input_mode', '営業利益率 (%)')
            
            if '営業利益 (百万円)' in row:
                # Amount Mode
                y_data['op_profit'] = row['営業利益 (百万円)'] * 1_000_000
                y_data['op_margin'] = y_data['op_profit'] / y_data['revenue'] if y_data['revenue'] != 0 else 0
            elif '営業利益率 (%)' in row:
                # Margin Mode
                y_data['op_margin'] = row['営業利益率 (%)'] / 100.0
                y_data['op_profit'] = y_data['revenue'] * y_data['op_margin']
            else:
                # Fallback to old NOPAT logic if columns missing (should not happen with new app.py)
                nopat_margin = row.get('NOPAT率 (%)', 10.0) / 100.0
                y_data['nopat'] = y_data['revenue'] * nopat_margin
                y_data['op_profit'] = y_data['nopat'] / (1 - base_inputs['tax_rate']) if base_inputs['tax_rate'] < 1 else y_data['nopat']
                y_data['op_margin'] = y_data['op_profit'] / y_data['revenue'] if y_data['revenue'] != 0 else 0

            # Calculate NOPAT from Operating Profit
            # NOPAT = Operating Profit * (1 - Tax Rate)
            if 'nopat' not in y_data: # If not calculated in fallback
                y_data['nopat'] = y_data['op_profit'] * (1 - base_inputs['tax_rate'])
            
            y_data['nopat_margin'] = y_data['nopat'] / y_data['revenue'] if y_data['revenue'] != 0 else 0
            
            # Calculations
            # IC is already calculated above based on input mode
            
            y_data['roic'] = y_data['nopat'] / y_data['ic'] if y_data['ic'] != 0 else 0
            
            # Value Creation Rate = NOPAT Margin - (IC/S * WACC)
            y_data['value_creation_rate'] = y_data['nopat_margin'] - (y_data['ic_ratio'] * wacc)
            
            y_data['eva'] = y_data['revenue'] * y_data['value_creation_rate']
            
            if idx > 0:
                y_data['eva_change'] = y_data['eva'] - prev_eva
            else:
                y_data['eva_change'] = 0
            
            y_data['pv_factor'] = (1 + wacc) ** (-idx)
            y_data['wacc'] = wacc
            y_data['roic_wacc_spread'] = y_data['roic'] - wacc
            y_data['roic_wacc_ratio'] = y_data['roic'] / wacc if wacc != 0 else 0
            
            if idx == 0:
                y_data['pv_of_eva'] = y_data['eva'] / wacc if wacc != 0 else 0
                y_data['pv_of_eva_change'] = y_data['pv_of_eva']
            else:
                y_data['pv_of_eva_change'] = (y_data['eva_change'] / wacc) * y_data['pv_factor'] if wacc != 0 else 0
            
            years.append(y_data)
            prev_eva = y_data['eva']
        
        # Create DataFrame
        df = pd.DataFrame(years)
        
        # Valuation Summary Calculations
        # X1: Book Value Equity
        x1 = base_inputs['book_value_equity']
        
        # X2: Excess Profit Value (PV of EVA at Year 0)
        x2 = years[0]['pv_of_eva']
        
        # X3-X12: Growth Value (Sum of PV of EVA Changes from Year 1 to 10)
        x3_x12_list = [y['pv_of_eva_change'] for y in years[1:]]
        x3_x12_sum = sum(x3_x12_list)
        
        # X12': Perpetual Growth Value
        x12_prime = 0
        if base_inputs['perpetual_growth'] > 0 and len(years) >= 11:
            year10 = years[10]
            # Get WACC from last year
            if 'WACC (%)' in table_data.columns:
                last_wacc = table_data.iloc[10]['WACC (%)'] / 100.0
            else:
                last_wacc = base_inputs.get('base_wacc', 0.06)
            denominator = last_wacc - base_inputs['perpetual_growth']
            if denominator > 0:
                x12_prime = (year10['eva'] * base_inputs['perpetual_growth']) / denominator * year10['pv_factor']
        
        # X14: Shareholder Value
        x14 = x1 + x2 + x3_x12_sum + x12_prime
        
        # X16: Market Cap
        x16 = base_inputs['market_cap']
        
        # X15: Gap
        x15 = x16 - x14
        
        summary = {
            'x1': x1,
            'x2': x2,
            'x3_x12': x3_x12_list,
            'x12_prime': x12_prime,
            'growth_value_total': x3_x12_sum + x12_prime,
            'x14': x14,
            'x15': x15,
            'x16': x16,
            'gap_percent': (x15 / x14 * 100) if x14 != 0 else 0
        }
        
        return df, summary

    def calculate_wacc(self, inputs):
        """
        Calculates WACC based on decomposed inputs (VI, COR, etc.)
        """
        # 1. Calculate Weighted Average VI
        vi_items = inputs.get('vi_items', [])
        vi_sum = sum(item['val'] * item['weight'] for item in vi_items)
        vi_weight_sum = sum(item['weight'] for item in vi_items)
        avg_vi = vi_sum / vi_weight_sum if vi_weight_sum > 0 else 0
        
        # 2. Calculate Weighted Average COR
        cor_items = inputs.get('cor_items', [])
        cor_sum = sum(item['val'] * item['weight'] for item in cor_items)
        cor_weight_sum = sum(item['weight'] for item in cor_items)
        avg_cor = cor_sum / cor_weight_sum if cor_weight_sum > 0 else 0
        
        # 3. Calculate Components
        unlevered_beta = avg_vi * avg_cor
        
        market_cap = inputs.get('wacc_market_cap', 0)
        debt = inputs.get('wacc_debt', 0)
        tax_rate = inputs.get('tax_rate', 0.3) # Default 30%
        
        leverage = 1 + (1 - tax_rate) * (debt / market_cap) if market_cap > 0 else 1
        levered_beta = unlevered_beta * leverage
        
        rp = inputs.get('risk_premium', 0.06) # Default 6%
        rfr = inputs.get('risk_free_rate', 0.01) # Default 1%
        
        coe = levered_beta * rp + rfr
        wacc = coe # Simplified as per original HTML
        
        return {
            'avg_vi': avg_vi,
            'avg_cor': avg_cor,
            'unlevered_beta': unlevered_beta,
            'leverage': leverage,
            'levered_beta': levered_beta,
            'coe': coe,
            'wacc': wacc
        }
