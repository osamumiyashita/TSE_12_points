
import duckdb
import pandas as pd
from datetime import datetime
import os

class ScenarioDatabase:
    """DuckDB database for storing calculation scenarios and results"""
    
    def __init__(self, db_path="data/scenarios.duckdb"):
        """Initialize database connection"""
        # Create data directory if it doesn't exist
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else "data", exist_ok=True)
        
        self.db_path = db_path
        self.conn = duckdb.connect(db_path)
        self._sql_cache = {}
        self._create_tables()
    
    def _load_sql(self, filename):
        """Load SQL from file (cached)"""
        if filename not in self._sql_cache:
            with open(os.path.join("sql", filename), "r", encoding="utf-8") as f:
                self._sql_cache[filename] = f.read()
        return self._sql_cache[filename]

    def _create_tables(self):
        """Create database schema"""
        # Scenarios table
        self.conn.execute(self._load_sql("create_tables.sql"))
        # Terminology mapping table
        self.conn.execute(self._load_sql("create_terminology_table.sql"))
    
    def save_scenario(self, name, input_mode, inputs, results, description=""):
        """Save a calculation scenario"""
        # Get next scenario ID
        max_id = self.conn.execute("SELECT COALESCE(MAX(scenario_id), 0) FROM scenarios").fetchone()[0]
        scenario_id = max_id + 1
        
        # Insert scenario metadata
        self.conn.execute(self._load_sql("insert_scenario.sql"), (scenario_id, name, datetime.now(), input_mode, description))
        
        # Save inputs based on mode
        # Always save base parameters to formula_inputs (even for table mode)
        # For table mode, we'll set formula-specific fields to None
        
        base_inputs = inputs if input_mode == 'formula' else inputs.get('base_params', {})
        
        self.conn.execute(self._load_sql("insert_formula_inputs.sql"), (
            scenario_id,
            base_inputs.get('initial_year'),
            base_inputs.get('revenue') if input_mode == 'formula' else None,
            base_inputs.get('growth_rate') if input_mode == 'formula' else None,
            base_inputs.get('op_profit') if input_mode == 'formula' else None,
            base_inputs.get('margin_change') if input_mode == 'formula' else None,
            base_inputs.get('ic') if input_mode == 'formula' else None,
            base_inputs.get('ic_ratio') if input_mode == 'formula' else None,
            base_inputs.get('ic_ratio_change') if input_mode == 'formula' else None,
            base_inputs.get('tax_rate'), # Common
            base_inputs.get('wacc') if input_mode == 'formula' else None,
            base_inputs.get('share_index'), # Common
            base_inputs.get('market_cap'), # Common
            str(base_inputs.get('market_cap_date')), # Common
            base_inputs.get('perpetual_growth'), # Common
            base_inputs.get('book_value_equity') # Common
        ))

        if input_mode == 'table':
            # Save table data
            table_data = inputs.get('table_data')
            if table_data is not None:
                for idx, row in table_data.iterrows():
                    self.conn.execute(self._load_sql("insert_table_inputs.sql"), (
                        scenario_id,
                        idx,
                        row['年度'],
                        row['売上高 (百万円)'],
                        row['NOPAT率 (%)'],
                        row['IC/S比率 (%)'],
                        row['WACC (%)']
                    ))
        
        # Save results
        self.conn.execute(self._load_sql("insert_results.sql"), (
            scenario_id,
            results.get('x1'),
            results.get('x2'),
            results.get('growth_value_total'),
            results.get('x14'),
            results.get('x15'),
            results.get('x16')
        ))
        
        return scenario_id
    
    def load_scenario(self, scenario_id):
        """Load a saved scenario"""
        # Get scenario metadata
        scenario = self.conn.execute(self._load_sql("select_scenario.sql"), (scenario_id,)).fetchdf()
        
        if len(scenario) == 0:
            return None
        
        input_mode = scenario['input_mode'].iloc[0]
        
        # Load inputs based on mode
        # Always load base params from formula_inputs
        base_params = self.conn.execute(self._load_sql("select_formula_inputs.sql"), (scenario_id,)).fetchdf().iloc[0].to_dict()
        
        if input_mode == 'formula':
            inputs = base_params
        else:
            inputs = {
                'base_params': base_params,
                'table_data': self.conn.execute(self._load_sql("select_table_inputs.sql"), (scenario_id,)).fetchdf()
            }
        
        # Load results
        results = self.conn.execute(self._load_sql("select_results.sql"), (scenario_id,)).fetchdf().iloc[0].to_dict()
        
        return {
            'scenario': scenario.iloc[0].to_dict(),
            'inputs': inputs,
            'results': results
        }
    
    def list_scenarios(self):
        """List all active (non-archived) scenarios"""
        # Check if is_archived column exists, if not add it (migration)
        try:
            self.conn.execute(self._load_sql("check_archived_column.sql"))
        except:
            self.conn.execute(self._load_sql("add_archived_column.sql"))
            
        return self.conn.execute(self._load_sql("list_scenarios.sql")).fetchdf()
    
    def delete_scenario(self, scenario_id):
        """Archive a scenario (Soft Delete)"""
        # Check if is_archived column exists, if not add it (migration)
        try:
            self.conn.execute(self._load_sql("check_archived_column.sql"))
        except:
            self.conn.execute(self._load_sql("add_archived_column.sql"))
            
        self.conn.execute(self._load_sql("archive_scenario.sql"), (scenario_id,))
    
    def delete_scenarios_batch(self, scenario_ids):
        """Archive multiple scenarios at once (Batch Soft Delete) - SQL-optimized"""
        if not scenario_ids:
            return
        
        # Check if is_archived column exists, if not add it (migration)
        try:
            self.conn.execute(self._load_sql("check_archived_column.sql"))
        except:
            self.conn.execute(self._load_sql("add_archived_column.sql"))
        
        # Use SQL batch operation
        placeholders = ', '.join(['?'] * len(scenario_ids))
        sql = self._load_sql('archive_scenarios_batch.sql').format(ids_placeholder=placeholders)
        self.conn.execute(sql, scenario_ids)

    def get_connection(self):
        """Get database connection"""
        return self.conn

    def add_terminology_mapping(self, id, ui_term, code_term, description):
        """Add or update a terminology mapping"""
        self.conn.execute(self._load_sql("insert_terminology.sql"), (id, ui_term, code_term, description))

    def get_terminology_mapping(self):
        """Get all terminology mappings"""
        return self.conn.execute("SELECT * FROM terminology_mapping").fetchdf()

    def get_archived_scenarios(self):
        """Get list of archived scenarios (is_active = 0)"""
        sql = self._load_sql('get_archived_scenarios.sql')
        return self.conn.execute(sql).df()

    def restore_scenarios_batch(self, scenario_ids):
        """Batch restore scenarios (set is_active = 1)"""
        if not scenario_ids:
            return
        placeholders = ', '.join(['?'] * len(scenario_ids))
        sql = self._load_sql('restore_scenarios_batch.sql').format(ids_placeholder=placeholders)
        self.conn.execute(sql, scenario_ids)
    
    def format_loaded_table_data(self, ldf):
        """Format loaded table data for display (Old/DB format -> New Transposed format)"""
        # Check if it's old format (has '年度' column) or DB format (has 'fiscal_year')
        if '年度' in ldf.columns or 'fiscal_year' in ldf.columns:
            # Need to transpose to New format: Rows=Parameters, Cols=Years
            
            # Reconstruct display dataframe (Old format / DB format)
            # Map DB columns to Display columns
            old_table = pd.DataFrame({
                '年度': ldf['fiscal_year'] if 'fiscal_year' in ldf.columns else ldf['年度'],
                '売上高 (百万円)': ldf['revenue'] if 'revenue' in ldf.columns else ldf['売上高 (百万円)'], 
                'NOPAT率 (%)': ldf['nopat_margin'] if 'nopat_margin' in ldf.columns else ldf['NOPAT率 (%)'],
                'IC/S比率 (%)': ldf['ic_s_ratio'] if 'ic_s_ratio' in ldf.columns else ldf['IC/S比率 (%)'],
                'WACC (%)': ldf['wacc'] if 'wacc' in ldf.columns else ldf['WACC (%)']
            })
            
            # Transpose to New format
            new_table = old_table.set_index('年度').T.reset_index()
            new_table.columns.name = None
            new_table = new_table.rename(columns={'index': '項目'})
            return new_table
        else:
            # Already in new format (or compatible)
            return ldf

    def close(self):
        """Close database connection"""
        self.conn.close()
