import os
import json
from datetime import datetime

# Simulated automated AI job research worker
# When deployed with Supabase credentials (SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY),
# this script writes directly to your cloud PostgreSQL database.

SAMPLE_DISCOVERED_JOBS = [
    {
        "title": "Senior AI/LLM Engineer",
        "company": "Anthropic",
        "location": "San Francisco, CA (Hybrid)",
        "salary_range": "$280,000 - $420,000 + Equity",
        "url": "https://www.anthropic.com/careers",
        "tier": "Tier 1"
    },
    {
        "title": "Staff LLM Systems Engineer",
        "company": "OpenAI",
        "location": "San Francisco, CA",
        "salary_range": "$350,000 - $550,000 + Equity",
        "url": "https://openai.com/careers",
        "tier": "Tier 1"
    },
    {
        "title": "RAG & Agent Infrastructure Engineer",
        "company": "LangChain",
        "location": "Remote (US)",
        "salary_range": "$220,000 - $310,000 + Equity",
        "url": "https://www.langchain.com/careers",
        "tier": "Tier 3"
    },
    {
        "title": "Member of Technical Staff - Fine-Tuning",
        "company": "Mistral AI",
        "location": "Remote / Paris",
        "salary_range": "$240,000 - $380,000",
        "url": "https://mistral.ai/careers",
        "tier": "Tier 1"
    }
]

def run_job_scanner():
    print(f"[{datetime.now().isoformat()}] Starting automated AI/LLM Job Research Worker...")
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
    
    if supabase_url and supabase_key:
        try:
            from supabase import create_client
            supabase = create_client(supabase_url, supabase_key)
            for job in SAMPLE_DISCOVERED_JOBS:
                res = supabase.table("job_postings").insert(job).execute()
                print(f"Inserted into Supabase: {job['title']} at {job['company']}")
        except Exception as e:
            print(f"Supabase connection error: {e}")
    else:
        print("SUPABASE_URL not configured. Discovered jobs queued locally:")
        print(json.dumps(SAMPLE_DISCOVERED_JOBS, indent=2))

if __name__ == "__main__":
    run_job_scanner()
