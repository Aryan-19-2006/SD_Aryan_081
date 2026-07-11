-- =============================================================
-- careersync — SQL Schema addendum (MODULE 10: Resume Analyzer)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS resume_data (
    id                      BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id                 BIGINT UNSIGNED NOT NULL UNIQUE,
    extracted_name          VARCHAR(150)    NOT NULL DEFAULT '',
    extracted_email         VARCHAR(254)    NOT NULL DEFAULT '',
    extracted_phone         VARCHAR(30)     NOT NULL DEFAULT '',
    extracted_skills        TEXT            NULL,
    extracted_education     TEXT            NULL,
    extracted_experience    TEXT            NULL,
    experience_years_guess  DECIMAL(4,1)    NULL,
    raw_text                LONGTEXT        NULL,
    analyzed_at             DATETIME(6)     NOT NULL,
    CONSTRAINT fk_resumedata_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
