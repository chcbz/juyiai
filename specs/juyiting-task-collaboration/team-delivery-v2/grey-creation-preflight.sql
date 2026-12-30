-- MySQL 8, read only. Select the isolated grey schema first. This is NOT a migration.
-- Ordinary v2 creation and fixed file references, separate from a pre-existing team canary.
-- Any row blocks the probe. Zero rows does not establish ACLs, route support or schema parity.
WITH required_tables AS (
    SELECT 'agent_task_creation_operation' AS expected_name
    UNION ALL SELECT 'agent_task_meta'
    UNION ALL SELECT 'task_plan'
    UNION ALL SELECT 'task_item'
    UNION ALL SELECT 'agent_task_event'
    UNION ALL SELECT 'agent_task_current_requirement'
    UNION ALL SELECT 'agent_task_requirement_snapshot'
    UNION ALL SELECT 'agent_personal_workspace_file'
    UNION ALL SELECT 'agent_personal_workspace_file_version'
    UNION ALL SELECT 'agent_personal_workspace_task_file_link'
    UNION ALL SELECT 'agent_personal_workspace_task_link_operation'
)
SELECT r.expected_name,
       CASE WHEN DATABASE() IS NULL THEN 'NO_SCHEMA'
            WHEN t.table_name IS NULL THEN 'MISSING_OR_INVISIBLE'
            WHEN t.table_type <> 'BASE TABLE' THEN 'NOT_BASE_TABLE'
            ELSE 'NOT_INNODB' END AS problem
FROM required_tables r
LEFT JOIN information_schema.tables t
  ON BINARY t.table_schema = BINARY DATABASE()
 AND BINARY t.table_name = BINARY r.expected_name
WHERE t.table_type IS NULL OR t.table_type <> 'BASE TABLE' OR t.engine IS NULL OR t.engine <> 'InnoDB'
ORDER BY r.expected_name;
