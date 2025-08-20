-- Database Schema for AEO Optimizer Platform
-- ==========================================
-- 
-- This file contains the complete database schema for the AEO platform
-- including all tables, indexes, and constraints.
--
-- Author: AEO Team
-- Date: August 2024

-- Users table: Store user account information and preferences
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(64) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(256),
    brands TEXT,  -- JSON array of user's brand names
    competitors TEXT,  -- JSON array of competitor brand names  
    api_keys TEXT,  -- JSON object of encrypted API keys
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Queries table: Store search queries and their metadata
CREATE TABLE IF NOT EXISTS queries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    search_term VARCHAR(500) NOT NULL,
    country VARCHAR(100),
    status VARCHAR(20) DEFAULT 'pending',  -- pending, processing, completed, failed
    engines TEXT,  -- JSON array of AI engines to query
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- Responses table: Store AI engine responses to queries
CREATE TABLE IF NOT EXISTS responses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    query_id INTEGER NOT NULL,
    llm_engine VARCHAR(50) NOT NULL,
    raw_response TEXT,
    mentions TEXT,  -- JSON array of brand/competitor mentions
    citations TEXT,  -- JSON array of source URLs and citations
    visibility_score REAL DEFAULT 0.0,
    status VARCHAR(20) DEFAULT 'pending',
    error_message TEXT,
    response_time REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (query_id) REFERENCES queries (id) ON DELETE CASCADE
);

-- Analytics table: Store daily aggregated metrics
CREATE TABLE IF NOT EXISTS analytics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    date DATE NOT NULL,
    total_queries INTEGER DEFAULT 0,
    total_responses INTEGER DEFAULT 0,
    total_mentions INTEGER DEFAULT 0,
    visibility_scores TEXT,  -- JSON object of engine -> average score
    engine_performance TEXT,  -- JSON object of performance metrics
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE,
    UNIQUE(user_id, date)  -- One record per user per day
);

-- Question Discovery table: Store Reddit question analysis results
CREATE TABLE IF NOT EXISTS question_discoveries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    root_query VARCHAR(200) NOT NULL,
    industry VARCHAR(100) NOT NULL,
    country VARCHAR(100) NOT NULL,
    questions_data TEXT,  -- JSON array of discovered questions
    subreddits_analyzed TEXT,  -- JSON array of analyzed subreddits
    total_posts_analyzed INTEGER DEFAULT 0,
    data_source VARCHAR(50) DEFAULT 'reddit_api',
    status VARCHAR(20) DEFAULT 'completed',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_users_username ON users (username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users (email);
CREATE INDEX IF NOT EXISTS idx_queries_user_id ON queries (user_id);
CREATE INDEX IF NOT EXISTS idx_queries_status ON queries (status);
CREATE INDEX IF NOT EXISTS idx_queries_created_at ON queries (created_at);
CREATE INDEX IF NOT EXISTS idx_responses_query_id ON responses (query_id);
CREATE INDEX IF NOT EXISTS idx_responses_llm_engine ON responses (llm_engine);
CREATE INDEX IF NOT EXISTS idx_responses_status ON responses (status);
CREATE INDEX IF NOT EXISTS idx_analytics_user_id ON analytics (user_id);
CREATE INDEX IF NOT EXISTS idx_analytics_date ON analytics (date);
CREATE INDEX IF NOT EXISTS idx_question_discoveries_industry ON question_discoveries (industry);
CREATE INDEX IF NOT EXISTS idx_question_discoveries_created_at ON question_discoveries (created_at);

-- Insert demo user for testing (if not exists)
INSERT OR IGNORE INTO users (id, username, email, password_hash, brands, competitors)
VALUES (
    1, 
    'demo', 
    'demo@example.com', 
    'pbkdf2:sha256:260000$demo$hash',  -- Password: demo123
    '["Tesla", "Apple", "Google", "Microsoft"]',
    '["BMW", "Samsung", "Amazon", "Meta"]'
);