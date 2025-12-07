SELECT 
    scenario_id as id, 
    scenario_name, 
    created_at as updated_at 
FROM 
    scenarios 
WHERE 
    is_archived = TRUE 
ORDER BY 
    created_at DESC;
