# GCC9BOX - EVA Projection & Waterfall Analysis

[![Version](https://img.shields.io/badge/version-1.3.0-blue.svg)](https://github.com/osamumiyashita/gcc9box)
[![Python](https://img.shields.io/badge/python-3.x-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/streamlit-latest-red.svg)](https://streamlit.io/)

A comprehensive Economic Value Added (EVA) analysis platform with dual input modes, scenario management, and advanced visualization capabilities.

## Features

### 📊 Dual Input Modes
- **Formula Mode**: Traditional 15-parameter input with automatic calculations
- **Table Mode**: Excel-like year-by-year direct input for granular control

### 💾 Scenario Management
- Save, load, and delete analysis scenarios
- DuckDB-powered persistent storage
- Compare multiple scenarios side-by-side
- Export to Excel (multi-sheet format)

### 📈 Advanced Visualization
- Cumulative waterfall chart showing value build-up
- Math operators (+, =) between summary cards
- Year-by-year projection tables
- Comparison charts (bar and stacked)

### 🎨 User Experience
- Tabbed interface (Analysis / Comparison)
- Input validation with helpful error messages
- Toast notifications for user actions
- Responsive layout

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/osamumiyashita/gcc9box.git
cd gcc9box

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py --server.port 8503
```

Or simply run `run_app.bat` on Windows.

### Requirements

- Python 3.x
- Streamlit
- Pandas
- Plotly
- DuckDB
- OpenPyXL

## Usage

### Formula Mode
1. Select "📐 フォーミュラモード" in the sidebar
2. Enter 15 financial parameters
3. Click "🔄 計算実行" to run analysis
4. View results: summary cards, waterfall chart, projection table

### Table Mode
1. Select "📋 テーブルモード" in the sidebar
2. Edit the year-by-year table directly
3. Click "🔄 計算実行" to run analysis
4. Results update based on your table inputs

### Scenario Management
1. After running analysis, enter a scenario name
2. Click "💾 シナリオ保存" to save
3. Use "📂 シナリオ読込" to load saved scenarios
4. Navigate to "Comparison" tab to compare multiple scenarios

## Version History

### v1.3.0 (2025-11-30) - Current
- ✅ Cumulative waterfall chart visualization
- ✅ Math operators (+, =) between summary cards
- ✅ Complete scenario management system
- ✅ Excel export functionality

### v1.2.0 (2025-11-29)
- ✅ DuckDB integration for scenario storage
- ✅ Scenario comparison view
- ✅ Multi-sheet Excel export

### v1.1.0 (2025-11-29)
- ✅ Table mode (Excel-like input)
- ✅ Dual input mode support
- ✅ Input validation

### v1.0.0 (2025-11-28)
- ✅ Original formula mode
- ✅ Basic EVA calculations
- ✅ WACC decomposed calculator
- ✅ Waterfall chart

## Project Structure

```
gcc9box/
├── app.py                      # Main Streamlit application
├── calculations.py             # EVA calculation engine
├── database.py                 # DuckDB scenario management
├── requirements.txt            # Python dependencies
├── run_app.bat                 # Windows launcher
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

## Development

### Git Workflow

```bash
# Make changes
git add .
git commit -m "Description of changes"

# Create version tag
git tag -a v1.4.0 -m "Version 1.4.0: New features"

# Push to GitHub
git push origin main
git push origin --tags
```

See [Git Workflow Guide](docs/git_workflow_guide.md) for detailed instructions.

### Running Tests

```bash
# Test database functionality
python step1_test_database.py

# Test table mode POC
python step2_table_poc.py
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is proprietary software developed by J-Phoenix Research Co., Ltd.

## Contact

**Developer**: Osamu Miyashita  
**Organization**: J-Phoenix Research Co., Ltd.  
**Repository**: https://github.com/osamumiyashita/gcc9box

## Acknowledgments

- Built with [Streamlit](https://streamlit.io/)
- Charts powered by [Plotly](https://plotly.com/)
- Database by [DuckDB](https://duckdb.org/)

---

**Current Version**: v1.3.0  
**Last Updated**: 2025-11-30
