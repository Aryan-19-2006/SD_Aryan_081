-- =============================================================
-- careersync — SQL Schema addendum (MODULE 13: Interview Scheduler)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql, schema_module3.sql, schema_module5.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS interview (
    id               BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    application_id   BIGINT UNSIGNED NOT NULL UNIQUE,
    scheduled_date   DATE            NOT NULL,
    scheduled_time   TIME            NOT NULL,
    meeting_link     VARCHAR(200)    NOT NULL DEFAULT '',
    location         VARCHAR(200)    NOT NULL DEFAULT '',
    notes            TEXT            NULL,
    status           VARCHAR(20)     NOT NULL DEFAULT 'SCHEDULED',
    created_at       DATETIME(6)     NOT NULL,
    updated_at       DATETIME(6)     NOT NULL,
    CONSTRAINT fk_interview_application FOREIGN KEY (application_id) REFERENCES application(id) ON DELETE CASCADE,
    CONSTRAINT chk_interview_status CHECK (status IN ('SCHEDULED','CONFIRMED','COMPLETED','CANCELLED')),
    INDEX idx_interview_date (scheduled_date),
    INDEX idx_interview_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
