-- =============================================================
-- careersync — SQL Schema addendum (MODULE 5: Application Management)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql and schema_module3.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS application (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    job_id              BIGINT UNSIGNED NOT NULL,
    applicant_id        BIGINT UNSIGNED NOT NULL,
    status              VARCHAR(20)     NOT NULL DEFAULT 'APPLIED',
    cover_letter        TEXT            NULL,
    applied_at          DATETIME(6)     NOT NULL,
    updated_at          DATETIME(6)     NOT NULL,
    CONSTRAINT fk_app_job FOREIGN KEY (job_id) REFERENCES job(id) ON DELETE CASCADE,
    CONSTRAINT fk_app_applicant FOREIGN KEY (applicant_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT chk_app_status CHECK (status IN
        ('APPLIED','SHORTLISTED','SELECTED','REJECTED','WITHDRAWN')),
    INDEX idx_app_status (status),
    INDEX idx_app_applicant (applicant_id),
    INDEX idx_app_job (job_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Enforces one *active* (non-withdrawn) application per job seeker per job.
-- MySQL 8.0.16+ supports functional/partial unique constraints via a
-- generated column, since plain CHECK-based partial uniqueness isn't
-- available. Recommended approach:
ALTER TABLE application
    ADD COLUMN active_flag TINYINT(1) AS (IF(status <> 'WITHDRAWN', 1, NULL)) STORED;
ALTER TABLE application
    ADD UNIQUE KEY uniq_active_application (job_id, applicant_id, active_flag);
