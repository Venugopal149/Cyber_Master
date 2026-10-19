-- Run once against the existing cyber_master database.
-- Store separate progress for every activity, not only one row per category.
ALTER TABLE progress
    DROP INDEX unique_user_module,
    ADD UNIQUE INDEX unique_user_activity (user_id, module_name, module_id);
