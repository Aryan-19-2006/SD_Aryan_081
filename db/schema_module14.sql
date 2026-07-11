-- =============================================================
-- careersync — SQL Schema addendum (MODULE 14: Real-time Chat)
-- Target: MySQL 8.0+ (InnoDB, utf8mb4)
-- Run after schema_module1.sql and schema_module5.sql
-- =============================================================

CREATE TABLE IF NOT EXISTS message (
    id              BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    application_id  BIGINT UNSIGNED NOT NULL,
    sender_id       BIGINT UNSIGNED NOT NULL,
    content         TEXT            NOT NULL,
    timestamp       DATETIME(6)     NOT NULL,
    is_read         TINYINT(1)      NOT NULL DEFAULT 0,
    CONSTRAINT fk_message_application FOREIGN KEY (application_id) REFERENCES application(id) ON DELETE CASCADE,
    CONSTRAINT fk_message_sender FOREIGN KEY (sender_id) REFERENCES user(id) ON DELETE CASCADE,
    INDEX idx_message_application_ts (application_id, timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- NOTE: "Online Status" (spec feature) is transient WebSocket presence,
-- not persisted — see chat/consumers.py. No table needed for it.
