-- Scenarios table
CREATE TABLE IF NOT EXISTS scenarios (
    scenario_id INTEGER PRIMARY KEY,
    scenario_name VARCHAR,
    created_at TIMESTAMP,
    input_mode VARCHAR,  -- 'formula' or 'table'
    description VARCHAR,
    is_archived BOOLEAN DEFAULT FALSE
);

-- Formula inputs table
CREATE TABLE IF NOT EXISTS formula_inputs (
    scenario_id INTEGER,
    initial_year VARCHAR,
    revenue DOUBLE,
    growth_rate DOUBLE,
    op_profit DOUBLE,
    margin_change DOUBLE,
    ic DOUBLE,
    ic_ratio DOUBLE,
    ic_ratio_change DOUBLE,
    tax_rate DOUBLE,
    wacc DOUBLE,
    share_index DOUBLE,
    market_cap DOUBLE,
    market_cap_date VARCHAR,
    perpetual_growth DOUBLE,
    book_value_equity DOUBLE,
    FOREIGN KEY (scenario_id) REFERENCES scenarios(scenario_id)
);

-- Table inputs (year-by-year data)
CREATE TABLE IF NOT EXISTS table_inputs (
    scenario_id INTEGER,
    year_index INTEGER,
    fiscal_year VARCHAR,
    revenue DOUBLE,
    nopat_margin DOUBLE,
    ic_s_ratio DOUBLE,
    wacc DOUBLE,
    FOREIGN KEY (scenario_id) REFERENCES scenarios(scenario_id)
);

-- Results table
CREATE TABLE IF NOT EXISTS results (
    scenario_id INTEGER,
    x1 DOUBLE,
    x2 DOUBLE,
    growth_value_total DOUBLE,
    x14 DOUBLE,
    x15 DOUBLE,
    x16 DOUBLE,
    FOREIGN KEY (scenario_id) REFERENCES scenarios(scenario_id)
);
