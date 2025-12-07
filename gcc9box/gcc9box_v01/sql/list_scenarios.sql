SELECT scenario_id, scenario_name, created_at, input_mode, description
FROM scenarios
WHERE is_archived = FALSE OR is_archived IS NULL
ORDER BY created_at DESC
