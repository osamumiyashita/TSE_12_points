#!/usr/bin/env python3
"""
Use Gemini 3 Pro to develop a financial web application
Demonstrates Gemini 3's code generation for real-world financial software
"""

import asyncio
from datetime import datetime
from dotenv import load_dotenv
from mcp_multi_ai_server import MultiAICoordinator

async def build_financial_webapp_with_gemini():
    """Have Gemini 3 Pro create a complete financial web application"""

    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    print("="*80)
    print("FINANCIAL WEB APPLICATION DEVELOPMENT")
    print("Developer: Gemini 3 Pro")
    print("="*80)
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    # Define the web application components to build
    components = [
        {
            "name": "Backend API - Company Data",
            "description": """
Create a Flask REST API for managing Japanese company financial data.

Requirements:
1. SQLite database with companies table (ticker, name, revenue, profit, assets, liabilities)
2. CRUD endpoints:
   - POST /api/companies - Add company
   - GET /api/companies - List all companies
   - GET /api/companies/<ticker> - Get company details
   - PUT /api/companies/<ticker> - Update company
   - DELETE /api/companies/<ticker> - Delete company
3. Endpoint GET /api/companies/<ticker>/metrics - Calculate ROE, ROIC, debt-to-equity
4. Error handling and input validation
5. CORS enabled
6. Include SQLAlchemy ORM models

File: backend/app.py
"""
        },
        {
            "name": "Frontend - Dashboard UI",
            "description": """
Create a React TypeScript dashboard for financial analysis.

Requirements:
1. Components:
   - CompanyList: Display companies in a table with sorting
   - CompanyDetail: Show detailed metrics with charts
   - AddCompany: Form to add new company
   - MetricsCard: Display ROE, ROIC, etc.
2. Use Material-UI for styling
3. Axios for API calls
4. React Router for navigation
5. Chart.js for visualizations
6. TypeScript with proper interfaces
7. Responsive design

File: frontend/src/App.tsx
"""
        },
        {
            "name": "Financial Calculations Module",
            "description": """
Create a Python module with comprehensive financial calculations.

Requirements:
1. Class FinancialMetrics with methods:
   - calculate_roe(net_income, shareholders_equity)
   - calculate_roic(net_operating_profit, invested_capital)
   - calculate_debt_to_equity(total_debt, shareholders_equity)
   - calculate_current_ratio(current_assets, current_liabilities)
   - calculate_sharpe_ratio(returns, risk_free_rate)
   - calculate_cagr(beginning_value, ending_value, years)
2. Edge case handling
3. Type hints
4. Comprehensive docstrings
5. Unit tests included

File: backend/financial_calculations.py
"""
        },
        {
            "name": "Database Schema & Models",
            "description": """
Create SQLAlchemy models for financial database.

Requirements:
1. Company model:
   - id, ticker (unique), name, industry, market_cap
   - revenue, profit, assets, liabilities, equity
   - created_at, updated_at timestamps
2. FinancialMetric model:
   - id, company_id (foreign key)
   - metric_name, value, calculation_date
   - Relationship to Company
3. Portfolio model:
   - id, name, created_by, total_value
   - Relationship to positions
4. Position model:
   - id, portfolio_id, company_id, shares, purchase_price
5. Database initialization script
6. Migration support

File: backend/models.py
"""
        },
        {
            "name": "Docker Configuration",
            "description": """
Create Docker setup for the financial web application.

Requirements:
1. Dockerfile for Flask backend (Python 3.11)
2. Dockerfile for React frontend (Node 18)
3. docker-compose.yml:
   - Backend service (port 5000)
   - Frontend service (port 3000)
   - PostgreSQL database service
   - Volume mounts for development
4. .dockerignore files
5. Environment variable configuration
6. Health checks
7. Development and production configurations

Files: Dockerfile.backend, Dockerfile.frontend, docker-compose.yml
"""
        }
    ]

    generated_code = {}

    for i, component in enumerate(components, 1):
        print(f"\n{'='*80}")
        print(f"COMPONENT {i}/{len(components)}: {component['name']}")
        print(f"{'='*80}")
        print(f"Task: {component['description'][:200]}...")
        print()
        print(f"Asking Gemini 3 Pro to develop this component...")
        print("-"*80)

        try:
            result = await coordinator.delegate_task(
                {
                    "prompt": component['description'],
                    "type": "code_generation"
                },
                preferred_ai="gemini"
            )

            generated_code[component['name']] = result['response']

            print(f"\nSUCCESS - Code generated ({len(result['response'])} characters)")
            print(f"AI Used: {result['ai_used']}")
            print("\nGenerated Code Preview:")
            print("-"*80)
            # Show first 500 chars
            preview = result['response'][:500]
            print(preview)
            if len(result['response']) > 500:
                print("...[truncated]...")
            print("-"*80)

            # Save to file
            filename = f"gemini_generated_{component['name'].lower().replace(' ', '_').replace('-', '_')}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"Component: {component['name']}\n")
                f.write(f"Generated by: Gemini 3 Pro\n")
                f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                f.write("="*80 + "\n\n")
                f.write(result['response'])

            print(f"\nFull code saved to: {filename}")

        except Exception as e:
            print(f"\nERROR: {e}")
            generated_code[component['name']] = f"Error: {e}"

        # Rate limiting
        if i < len(components):
            print(f"\nWaiting 5 seconds before next component...")
            await asyncio.sleep(5)

    # Final summary
    print("\n" + "="*80)
    print("DEVELOPMENT COMPLETE")
    print("="*80)
    print(f"\nTotal Components: {len(components)}")
    print(f"Successfully Generated: {sum(1 for v in generated_code.values() if not v.startswith('Error'))}")
    print(f"Failed: {sum(1 for v in generated_code.values() if v.startswith('Error'))}")

    print("\n" + "="*80)
    print("GENERATED FILES:")
    print("="*80)
    for name in generated_code.keys():
        filename = f"gemini_generated_{name.lower().replace(' ', '_').replace('-', '_')}.txt"
        status = "SUCCESS" if not generated_code[name].startswith('Error') else "FAILED"
        print(f"[{status}] {filename}")

    print("\n" + "="*80)
    print("NEXT STEPS:")
    print("="*80)
    print("1. Review the generated code files")
    print("2. Extract code from .txt files to proper project structure")
    print("3. Test the backend API endpoints")
    print("4. Test the frontend components")
    print("5. Deploy using Docker compose")

    print("\nGemini 3 Pro has completed the financial web application development!")

async def quick_demo():
    """Quick demo - single component"""

    load_dotenv()
    coordinator = MultiAICoordinator()
    coordinator.initialize_clients()

    print("="*80)
    print("QUICK DEMO: Gemini 3 Pro Financial Web App Development")
    print("="*80)

    prompt = """
Create a complete Flask REST API for a company ranking system.

Requirements:
1. SQLite database with companies table
2. Endpoints:
   - GET /api/companies - List all with pagination
   - GET /api/companies/top - Get top 10 by ROIC
   - POST /api/companies - Add new company
   - GET /api/companies/<id>/rank - Get company rank
3. Calculate and return ROIC, ROE, ranking
4. Input validation with marshmallow
5. Error handling
6. API documentation with Flask-RESTX/Swagger
7. Complete, production-ready code

Include all necessary imports, models, schemas, and routes.
"""

    print("\nTask: Build Company Ranking REST API")
    print("Developer: Gemini 3 Pro")
    print("\nGenerating code...")
    print("-"*80)

    result = await coordinator.delegate_task(
        {"prompt": prompt, "type": "code_generation"},
        preferred_ai="gemini"
    )

    print("\n" + "="*80)
    print("GENERATED CODE:")
    print("="*80)
    print(result['response'])
    print("\n" + "="*80)

    # Save to file
    with open("gemini_flask_ranking_api.py", 'w', encoding='utf-8') as f:
        f.write("# Generated by Gemini 3 Pro\n")
        f.write(f"# Timestamp: {datetime.now().isoformat()}\n\n")
        f.write(result['response'])

    print(f"\nCode saved to: gemini_flask_ranking_api.py")
    print(f"Code length: {len(result['response'])} characters")
    print(f"AI used: {result['ai_used']}")

if __name__ == "__main__":
    print("\nSelect mode:")
    print("1. Full web application (5 components) - Takes ~5 minutes")
    print("2. Quick demo (1 component) - Takes ~30 seconds")

    choice = input("\nEnter choice (1 or 2): ").strip()

    try:
        if choice == "1":
            asyncio.run(build_financial_webapp_with_gemini())
        else:
            asyncio.run(quick_demo())
    except KeyboardInterrupt:
        print("\n\nDevelopment interrupted by user.")
    except Exception as e:
        print(f"\n\nError: {e}")
