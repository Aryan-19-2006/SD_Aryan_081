-- =============================================================
-- careersync — SQL Schema addendum (MODULE 7: Saved Jobs)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql and schema_module3.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS saved_job (
    id          BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id     BIGINT UNSIGNED NOT NULL,
    job_id      BIGINT UNSIGNED NOT NULL,
    saved_at    DATETIME(6)     NOT NULL,
    CONSTRAINT fk_savedjob_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT fk_savedjob_job  FOREIGN KEY (job_id)  REFERENCES job(id)  ON DELETE CASCADE,
    UNIQUE KEY uniq_user_job (user_id, job_id),
    INDEX idx_savedjob_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
