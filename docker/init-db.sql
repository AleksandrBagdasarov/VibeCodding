-- Initialize PostgreSQL extensions for Cognitive Project Manager

-- Enable UUID extension (used for primary keys)
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable pgvector extension (for future AI/embedding features)
-- Uncomment when you have vector search requirements
-- CREATE EXTENSION IF NOT EXISTS vector;

-- Create database if it doesn't exist (handled by POSTGRES_DB env var)
-- Just for reference, the database is created automatically

-- Set up proper encoding
ALTER DATABASE cognitive_pm SET timezone TO 'UTC';

COMMENT ON DATABASE cognitive_pm IS 'Cognitive Project Manager - AI-powered project management';
