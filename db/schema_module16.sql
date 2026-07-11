-- =============================================================
-- careersync — SQL Schema addendum (MODULE 16: Job Alerts & Notifications)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS notification (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id             BIGINT UNSIGNED NOT NULL,
    notification_type   VARCHAR(30)     NOT NULL DEFAULT 'GENERAL',
    title               VARCHAR(200)    NOT NULL,
    message             TEXT            NULL,
    link                VARCHAR(255)    NOT NULL DEFAULT '',
    is_read             TINYINT(1)      NOT NULL DEFAULT 0,
    created_at          DATETIME(6)     NOT NULL,
    CONSTRAINT fk_notification_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT chk_notification_type CHECK (notification_type IN
        ('NEW_JOB','APPLICATION_STATUS','INTERVIEW','GENERAL')),
    INDEX idx_notification_user_read (user_id, is_read)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS job_alert (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id       BIGINT UNSIGNED NOT NULL,
    keyword       VARCHAR(100)    NOT NULL DEFAULT '',
    category      VARCHAR(20)     NOT NULL DEFAULT '',
    location      VARCHAR(100)    NOT NULL DEFAULT '',
    job_type      VARCHAR(20)     NOT NULL DEFAULT '',
    is_active     TINYINT(1)      NOT NULL DEFAULT 1,
    created_at    DATETIME(6)     NOT NULL,
    CONSTRAINT fk_jobalert_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    INDEX idx_jobalert_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
