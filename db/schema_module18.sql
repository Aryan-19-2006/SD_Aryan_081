-- =============================================================
-- careersync — SQL Schema addendum (MODULE 18: Resume Builder)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS resume_template (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(50)     NOT NULL UNIQUE,
    slug          VARCHAR(50)     NOT NULL UNIQUE,
    description   VARCHAR(200)    NOT NULL DEFAULT ''
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS resume_project (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id       BIGINT UNSIGNED NOT NULL,
    title         VARCHAR(150)    NOT NULL,
    description   TEXT            NULL,
    tech_stack    VARCHAR(255)    NOT NULL DEFAULT '',
    link          VARCHAR(200)    NOT NULL DEFAULT '',
    `order`       INT UNSIGNED    NOT NULL DEFAULT 0,
    CONSTRAINT fk_project_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS resume_builder_profile (
    id            BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    user_id       BIGINT UNSIGNED NOT NULL UNIQUE,
    summary       TEXT            NULL,
    template_id   BIGINT UNSIGNED NULL,
    updated_at    DATETIME(6)     NOT NULL,
    CONSTRAINT fk_builder_user FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    CONSTRAINT fk_builder_template FOREIGN KEY (template_id) REFERENCES resume_template(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Skills, education, and experience are NOT duplicated here — the PDF is
-- generated from job_seeker_profile (Module 1) + resume_project at
-- download time. See resumeai/pdf_builder.py.
