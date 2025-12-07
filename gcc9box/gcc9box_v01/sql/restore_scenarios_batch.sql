UPDATE scenarios 
SET is_archived = FALSE 
WHERE scenario_id IN ({ids_placeholder});
