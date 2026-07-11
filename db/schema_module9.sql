-- =============================================================
-- careersync — SQL Schema addendum (MODULE 9: Certificate Management)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS certificate (
    id                    BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id               BIGINT UNSIGNED NOT NULL,
    title                 VARCHAR(150)    NOT NULL,
    issuing_organization  VARCHAR(150)    NOT NULL DEFAULT '',
    issue_date            DATE            NULL,
    file                  VARCHAR(255)    NOT NULL,
    created_at            DATETIME(6)     NOT NULL,
    CONSTRAINT fk_certificate_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    INDEX idx_certificate_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
