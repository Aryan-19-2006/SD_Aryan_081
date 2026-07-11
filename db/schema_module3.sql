-- =============================================================
-- careersync — SQL Schema addendum (MODULE 3: Job Management)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS job (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    recruiter_id        BIGINT UNSIGNED NOT NULL,
    title               VARCHAR(150)    NOT NULL,
    description         TEXT            NOT NULL,
    requirements        TEXT            NOT NULL,
    location            VARCHAR(100)    NOT NULL,
    job_type            VARCHAR(20)     NOT NULL DEFAULT 'FULL_TIME',
    category            VARCHAR(20)     NOT NULL DEFAULT 'OTHER',
    salary_min          DECIMAL(12,2)   NULL,
    salary_max          DECIMAL(12,2)   NULL,
    salary_currency     VARCHAR(10)     NOT NULL DEFAULT 'INR',
    vacancies           INT UNSIGNED    NOT NULL DEFAULT 1,
    expiration_date     DATE            NOT NULL,
    is_active           TINYINT(1)      NOT NULL DEFAULT 1,
    created_at          DATETIME(6)     NOT NULL,
    updated_at          DATETIME(6)     NOT NULL,
    CONSTRAINT fk_job_recruiter FOREIGN KEY (recruiter_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT chk_job_type CHECK (job_type IN ('FULL_TIME','PART_TIME','INTERNSHIP','REMOTE')),
    CONSTRAINT chk_job_category CHECK (category IN
        ('SOFTWARE','DATA','DESIGN','MARKETING','SALES','OPERATIONS','HR','FINANCE','OTHER')),
    INDEX idx_job_type (job_type),
    INDEX idx_job_category (category),
    INDEX idx_job_location (location),
    INDEX idx_job_expiration (expiration_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
