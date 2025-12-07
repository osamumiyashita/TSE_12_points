CREATE TABLE IF NOT EXISTS terminology_mapping (
    id INTEGER PRIMARY KEY,
    ui_term VARCHAR,
    code_term VARCHAR,
    description VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
