UPDATE scenarios 
SET is_archived = TRUE 
WHERE scenario_id IN ({ids_placeholder})
