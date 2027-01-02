-- MySQL 8, read only. Run as the grey application user, in addition to the two
-- business preflights. The isolated Starter also consumes these tables/columns.
-- Empty output does not establish privileges, queue ownership or job readiness.
WITH runtime_fields AS (
    SELECT 'oauth_client' AS relation_name, 'client_settings' AS field_name
    UNION ALL SELECT 'user_info', 'auth_epoch'
    UNION ALL SELECT 'user_business_membership', 'client_id'
    UNION ALL SELECT 'CORE_LOG', 'uri'
    UNION ALL SELECT 'agent_persona', 'catalog_client_key'
    UNION ALL SELECT 'agent_persona_model', 'model_revision'
    UNION ALL SELECT 'economy_hosting_model_plan', 'plan_version'
    UNION ALL SELECT 'agent_runtime', 'persona_code'
    UNION ALL SELECT 'agent_runtime', 'abilities'
    UNION ALL SELECT 'agent_runtime', 'pricing_installation_id'
    UNION ALL SELECT 'agent_runtime', 'pricing_binding_id'
    UNION ALL SELECT 'agent_runtime', 'pricing_generation'
    UNION ALL SELECT 'agent_runtime', 'pricing_sequence'
    UNION ALL SELECT 'agent_runtime', 'pricing_config_sha'
    UNION ALL SELECT 'agent_runtime', 'pricing_profiles_json'
    UNION ALL SELECT 'agent_runtime', 'pricing_observed_at'
    UNION ALL SELECT 'agent_runtime', 'model_sync_installation'
    UNION ALL SELECT 'agent_runtime', 'model_sync_generation'
    UNION ALL SELECT 'agent_runtime', 'model_sync_revision'
    UNION ALL SELECT 'agent_runtime', 'model_sync_status'
    UNION ALL SELECT 'agent_command_delivery', 'target_agent_id'
    UNION ALL SELECT 'agent_outbox_event', 'destination'
    UNION ALL SELECT 'chat_request', 'request_id'
    UNION ALL SELECT 'chat_turn', 'turn_id'
    UNION ALL SELECT 'chat_dispatch_outbox', 'dispatch_id'
    UNION ALL SELECT 'chat_interaction_step', 'step_id'
    UNION ALL SELECT 'chat_step_execution_link', 'execution_id'
    UNION ALL SELECT 'economy_task_cost_sample', 'projection_pending'
    UNION ALL SELECT 'hall_request_draft', 'state'
    UNION ALL SELECT 'hall_private_case', 'revision'
    UNION ALL SELECT 'hall_case_execution', 'revision_no'
    UNION ALL SELECT 'hall_private_mark', 'snapshot_state'
    UNION ALL SELECT 'agent_personal_workspace_execution', 'execution_mode'
    UNION ALL SELECT 'agent_personal_workspace_execution', 'execution_protocol_version'
    UNION ALL SELECT 'agent_personal_workspace_execution', 'conversation_provider_started_at'
    UNION ALL SELECT 'agent_personal_workspace_execution', 'task_grant_id'
    UNION ALL SELECT 'agent_personal_workspace_execution', 'task_grant_version'
    UNION ALL SELECT 'agent_personal_workspace_execution', 'assignment_revision'
    UNION ALL SELECT 'agent_personal_workspace_execution', 'business_scope'
), requirement_tables AS (
    SELECT 'agent_task_current_requirement' AS relation_name
    UNION ALL SELECT 'agent_task_requirement_snapshot'
), scope_fields AS (
    -- ConfirmedScopeJson.COLUMNS is selected even for plain-text requests.
    SELECT 'scope_schema' AS field_name
    UNION ALL SELECT 'scope_json'
    UNION ALL SELECT 'scope_sha256'
    UNION ALL SELECT 'scope_input_sha256'
    UNION ALL SELECT 'scope_confirmed_at'
), dependencies AS (
    SELECT relation_name, field_name, FALSE AS is_scope FROM runtime_fields
    UNION ALL
    SELECT relation_name, field_name, TRUE FROM requirement_tables CROSS JOIN scope_fields
), checks AS (
    SELECT d.relation_name, d.field_name,
           CASE WHEN DATABASE() IS NULL THEN 'NO_SCHEMA'
                WHEN t.table_name IS NULL THEN 'MISSING_OR_INVISIBLE'
                WHEN t.table_type <> 'BASE TABLE' THEN 'NOT_BASE_TABLE'
                WHEN t.engine IS NULL OR t.engine <> 'InnoDB' THEN 'NOT_INNODB'
                WHEN c.column_name IS NULL THEN 'MISSING_COLUMN'
                -- Unconfirmed requirements store NULL in every scope column.
                WHEN d.is_scope AND c.is_nullable = 'NO' THEN 'SCOPE_NOT_NULLABLE'
                -- RegisteredPricingProfiles withdraws reports with NULL. CostProfileReportJson accepts 1 MiB.
                WHEN d.relation_name = 'agent_runtime' AND d.field_name IN ('pricing_profiles_json', 'pricing_config_sha')
                     AND c.is_nullable = 'NO' THEN 'WITHDRAWAL_NOT_NULLABLE'
                WHEN d.relation_name = 'agent_runtime' AND d.field_name = 'pricing_profiles_json'
                     AND c.data_type NOT IN ('mediumtext', 'longtext') THEN 'COST_REPORT_STORAGE_INCOMPATIBLE'
           END AS problem
    FROM dependencies d
    LEFT JOIN information_schema.tables t
      ON BINARY t.table_schema = BINARY DATABASE()
     AND IF(@@lower_case_table_names = 0, BINARY t.table_name = BINARY d.relation_name,
            BINARY LOWER(t.table_name) = BINARY LOWER(d.relation_name))
    LEFT JOIN information_schema.columns c
      ON BINARY c.table_schema = BINARY t.table_schema
     AND BINARY c.table_name = BINARY t.table_name
     AND BINARY LOWER(c.column_name) = BINARY d.field_name
)
SELECT relation_name, field_name, problem FROM checks
WHERE problem IS NOT NULL ORDER BY relation_name, field_name;
