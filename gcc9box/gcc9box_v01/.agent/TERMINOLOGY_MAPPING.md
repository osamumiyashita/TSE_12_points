# Terminology Mapping: UI vs. Code

> [!IMPORTANT]
> This document tracks the intentional divergence between User Interface terms and Backend Code terms.
> **ALWAYS consult this table before making changes to ensure consistency.**

## Context
In **November 2025**, a decision was made to change the user-facing terminology from **"Scenario" (シナリオ)** to **"Model" (モデル)** to better reflect the business usage of the application.

However, to maintain system stability and avoid risky refactoring, the backend code (Database tables, Python variables, API endpoints) continues to use the original term **"Scenario"**.

## Terminology Master Table

| Concept | UI Term (Display) | Code Term (Backend) | Notes |
| :--- | :--- | :--- | :--- |
| **Saved Input Set** | **モデル (Model)** | `scenario` | Used in DB table `scenarios`, variable `scenario_id` |
| **Management** | **モデル管理** | `Scenario Management` | Sidebar section title |
| **Save Action** | **モデル保存** | `save_scenario` | Function name |
| **Load Action** | **モデル読込** | `load_scenario` | Function name |
| **Restore Action** | **モデル復活** | `restore_scenario` | Function name |

## Database Implementation
A dedicated table `terminology_mapping` exists in the DuckDB database to formally record this mapping for future reference.

```sql
SELECT * FROM terminology_mapping;
```

## Rules for Developers
1.  **UI Changes**: When adding new UI features, always use **"モデル" (Model)**.
2.  **Code Changes**: When writing Python/SQL, continue using **`scenario`**.
3.  **Do NOT Rename**: Do not attempt to rename `scenario` to `model` in the backend unless explicitly authorized for a full refactor.
