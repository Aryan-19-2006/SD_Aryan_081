-- =============================================================
-- careersync — SQL Schema (MODULE 1: Auth & User Management)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- This mirrors what Django's makemigrations/migrate will generate
-- for the `accounts` app — provided for reference / manual review.
-- =============================================================

CREATE TABLE IF NOT EXISTS user (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    password            VARCHAR(128)    NOT NULL,
    last_login          DATETIME(6)     NULL,
    is_superuser        TINYINT(1)      NOT NULL DEFAULT 0,
    username            VARCHAR(150)    NOT NULL UNIQUE,
    first_name          VARCHAR(150)    NOT NULL DEFAULT '',
    last_name           VARCHAR(150)    NOT NULL DEFAULT '',
    is_staff            TINYINT(1)      NOT NULL DEFAULT 0,
    is_active           TINYINT(1)      NOT NULL DEFAULT 1,
    date_joined         DATETIME(6)     NOT NULL,
    email               VARCHAR(254)    NOT NULL UNIQUE,
    role                VARCHAR(20)     NOT NULL DEFAULT 'JOB_SEEKER',
    phone               VARCHAR(15)     NOT NULL DEFAULT '',
    created_at          DATETIME(6)     NOT NULL,
    updated_at          DATETIME(6)     NOT NULL,
    CONSTRAINT chk_user_role CHECK (role IN ('JOB_SEEKER', 'RECRUITER', 'ADMIN')),
    INDEX idx_user_email (email),
    INDEX idx_user_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS job_seeker_profile (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id             BIGINT UNSIGNED NOT NULL UNIQUE,
    location            VARCHAR(100)    NOT NULL DEFAULT '',
    skills              TEXT            NULL,
    education           TEXT            NULL,
    experience_years    DECIMAL(4,1)    NOT NULL DEFAULT 0.0,
    bio                 TEXT            NULL,
    profile_picture     VARCHAR(255)    NULL,
    resume              VARCHAR(255)    NULL,
    created_at          DATETIME(6)     NOT NULL,
    updated_at          DATETIME(6)     NOT NULL,
    CONSTRAINT fk_jsp_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS recruiter_profile (
    id                  BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id             BIGINT UNSIGNED NOT NULL UNIQUE,
    company_name        VARCHAR(150)    NOT NULL DEFAULT '',
    company_website     VARCHAR(200)    NOT NULL DEFAULT '',
    company_description TEXT            NULL,
    company_logo        VARCHAR(255)    NULL,
    designation         VARCHAR(100)    NOT NULL DEFAULT '',
    verification_status VARCHAR(20)     NOT NULL DEFAULT 'PENDING',
    created_at          DATETIME(6)     NOT NULL,
    updated_at          DATETIME(6)     NOT NULL,
    CONSTRAINT fk_rp_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT chk_rp_status CHECK (verification_status IN ('PENDING', 'VERIFIED', 'REJECTED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Upcoming modules will ALTER/extend this schema with:
--   jobs, applications, saved_job, company_review, certificate,
--   interview, notification, message, skill_assessment, assessment_result,
--   resume_data, resume_template, recommendation, recruiter_verification,
--   job_alert
