from st_aggrid import AgGrid, GridOptionsBuilder, JsCode
import pandas as pd

def create_unit_conversion_grid(
    data: pd.DataFrame,
    input_unit: str = "円",
    display_unit: str = "百万円",
    editable: bool = True
):
    """
    Create AG Grid with unit conversion for currency values.

    Args:
        data: DataFrame with columns in 円 (base unit)
        input_unit: Unit for user input (円, 千円, 百万円, 億円)
        display_unit: Unit for display (百万円, 億円)
        editable: Whether grid is editable

    Returns:
        Grid response with edited data
    """
    # Unit multipliers (to convert TO 円)
    input_multipliers = {
        "円": 1,
        "千円": 1_000,
        "百万円": 1_000_000,
        "億円": 100_000_000
    }

    # Display divisors (to convert FROM 円)
    display_divisors = {
        "百万円": 1_000_000,
        "億円": 100_000_000
    }

    input_mult = input_multipliers.get(input_unit, 1)
    display_div = display_divisors.get(display_unit, 1_000_000)

    # Build grid options
    gb = GridOptionsBuilder.from_dataframe(data)

    # Configure currency columns with unit conversion
    currency_columns = ['revenue', 'op_profit', 'ic', 'market_cap', 'book_value_equity']
    
    for col in currency_columns:
        if col in data.columns:
            # ValueGetter: Convert from 円 to display unit
            value_getter = JsCode(f"""
                function(params) {{
                    if (params.data.{col} == null) return null;
                    return params.data.{col} / {display_div};
                }}
            """)

            # ValueSetter: Convert from input unit to 円
            value_setter = JsCode(f"""
                function(params) {{
                    if (params.newValue == null) return false;
                    params.data.{col} = params.newValue * {input_mult};
                    return true;
                }}
            """)

            # ValueFormatter: Add commas and decimals
            value_formatter = JsCode("""
                function(params) {
                    if (params.value == null) return '';
                    return params.value.toLocaleString('ja-JP', {
                        minimumFractionDigits: 0,
                        maximumFractionDigits: 2
                    });
                }
            """)

            gb.configure_column(
                col,
                editable=editable,
                valueGetter=value_getter,
                valueSetter=value_setter,
                valueFormatter=value_formatter,
                type=["numericColumn", "numberColumnFilter", "customNumericFormat"],
            )

    # Configure percentage columns
    percentage_columns = ['growth_rate', 'op_margin', 'ic_ratio', 'tax_rate', 'wacc', 'perpetual_growth']
    
    for col in percentage_columns:
        if col in data.columns:
            # ValueGetter: Convert 0.1 to 10
            value_getter = JsCode(f"""
                function(params) {{
                    if (params.data.{col} == null) return null;
                    return params.data.{col} * 100;
                }}
            """)

            # ValueSetter: Convert 10 to 0.1
            value_setter = JsCode(f"""
                function(params) {{
                    if (params.newValue == null) return false;
                    params.data.{col} = params.newValue / 100;
                    return true;
                }}
            """)

            # ValueFormatter: Add % symbol
            value_formatter = JsCode("""
                function(params) {
                    if (params.value == null) return '';
                    return params.value.toFixed(2) + '%';
                }
            """)

            gb.configure_column(
                col,
                editable=editable,
                valueGetter=value_getter,
                valueSetter=value_setter,
                valueFormatter=value_formatter,
            )

    # Grid options
    gb.configure_grid_options(
        enableRangeSelection=True,
        suppressMovableColumns=False,
        enableCellChangeFlash=True,
        rowSelection='multiple',
        suppressRowClickSelection=True,
        groupSelectsChildren=True,
        groupSelectsFiltered=True,
    )

    grid_options = gb.build()

    # Display grid
    grid_response = AgGrid(
        data,
        gridOptions=grid_options,
        enable_enterprise_modules=False,
        update_mode='MODEL_CHANGED',
        fit_columns_on_grid_load=True,
        allow_unsafe_jscode=True,  # Required for JsCode
        theme='streamlit',
        height=400,
    )

    return grid_response
