-- CareerAI Supabase Database Schema

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Career Profile
CREATE TABLE IF NOT EXISTS career_profile (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    target_role VARCHAR(255) DEFAULT 'AI/LLM Engineer',
    target_comp VARCHAR(255) DEFAULT '$230K-$600K+ TC',
    readiness_score INT DEFAULT 12,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 2. Skills Tracking
CREATE TABLE IF NOT EXISTS skills (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    tier VARCHAR(50) NOT NULL, -- 'tier1', 'tier2', 'tier3', 'tier4'
    current_level VARCHAR(50) DEFAULT 'unknown', -- 'unknown', 'beginner', 'intermediate', 'advanced', 'expert'
    target_level VARCHAR(50) DEFAULT 'Expert',
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 3. Projects Tracking
CREATE TABLE IF NOT EXISTS projects (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    tagline TEXT,
    progress INT DEFAULT 0,
    files_count INT DEFAULT 0,
    interview_impact VARCHAR(100),
    salary_premium VARCHAR(100),
    tech_stack TEXT[]
);

-- 4. Job Postings (Auto-Discovered by Cron)
CREATE TABLE IF NOT EXISTS job_postings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    salary_range VARCHAR(255),
    url TEXT,
    tier VARCHAR(50), -- 'Tier 1', 'Tier 2', 'Tier 3'
    status VARCHAR(50) DEFAULT 'discovered', -- 'discovered', 'applied', 'interviewing', 'rejected', 'offer'
    discovered_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 5. Learning Tasks
CREATE TABLE IF NOT EXISTS learning_tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    day_number INT NOT NULL,
    date_label VARCHAR(100),
    title VARCHAR(255) NOT NULL,
    detail TEXT,
    hours VARCHAR(50),
    completed BOOLEAN DEFAULT FALSE,
    week_number INT DEFAULT 1
);

-- 6. Market Intelligence & Trending Skills
CREATE TABLE IF NOT EXISTS market_intelligence (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    type VARCHAR(50) NOT NULL, -- 'salary', 'hot_skill', 'trend'
    title VARCHAR(255) NOT NULL,
    detail TEXT,
    metadata JSONB,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Initial Data Ingestion
INSERT INTO career_profile (readiness_score) VALUES (12) ON CONFLICT DO NOTHING;

INSERT INTO projects (name, tagline, progress, files_count, interview_impact, salary_premium, tech_stack) VALUES
('IntelliRAG', 'Production-Grade RAG System with Evaluation Pipeline', 40, 22, 'Critical', '+25-40%', ARRAY['LangChain', 'pgvector', 'RAGAS', 'FastAPI', 'Cohere']),
('AgentForge', 'Multi-Agent AI Workflow System', 25, 9, 'Critical', 'Surging', ARRAY['LangGraph', 'MCP', 'WebSocket', 'Langfuse']),
('TuneLab', 'LLM Fine-Tuning Pipeline with Evaluation', 20, 7, 'Critical', '+25-40%', ARRAY['PyTorch', 'QLoRA', 'PEFT', 'W&B', 'GGUF'])
ON CONFLICT (name) DO NOTHING;
