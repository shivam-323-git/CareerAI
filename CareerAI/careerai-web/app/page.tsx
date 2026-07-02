'use client';

import React, { useState, useEffect } from 'react';
import { supabase } from '../lib/supabase';

export default function DashboardPage() {
  const [readinessScore, setReadinessScore] = useState(12);
  const [jobCount, setJobCount] = useState(4);
  const [isCloudSynced, setIsCloudSynced] = useState(false);

  useEffect(() => {
    async function fetchCloudData() {
      if (!supabase) return;
      try {
        const { data: profile } = await supabase.from('career_profile').select('*').single();
        if (profile) {
          setReadinessScore(profile.readiness_score);
          setIsCloudSynced(true);
        }

        const { count } = await supabase.from('job_postings').select('*', { count: 'exact', head: true });
        if (count !== null) {
          setJobCount(count);
        }
      } catch (err) {
        console.warn('Operating in local state until Supabase API keys are attached.', err);
      }
    }
    fetchCloudData();
  }, []);

  return (
    <div style={{ padding: '32px', maxWidth: '1200px', margin: '0 auto' }}>
      {/* Top Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '24px', borderBottom: '1px solid rgba(148,163,184,0.1)', paddingBottom: '16px' }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '24px', fontWeight: 800, background: 'linear-gradient(135deg, #818cf8, #a78bfa)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            ⚡ CareerAI Cloud Command Center
          </h1>
          <p style={{ margin: '4px 0 0 0', color: '#94a3b8', fontSize: '13px' }}>
            24/7 Always-On Career Engine & Automated Research System
          </p>
        </div>
        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <span style={{
            fontSize: '11px',
            padding: '4px 12px',
            borderRadius: '100px',
            fontWeight: 600,
            backgroundColor: isCloudSynced ? 'rgba(74,222,128,0.15)' : 'rgba(251,191,36,0.15)',
            color: isCloudSynced ? '#4ade80' : '#fbbf24',
            border: `1px solid ${isCloudSynced ? 'rgba(74,222,128,0.3)' : 'rgba(251,191,36,0.3)'}`
          }}>
            {isCloudSynced ? '🟢 Supabase Cloud Live' : '🟡 Cloud Ready (Pending Vercel/Supabase Keys)'}
          </span>
        </div>
      </div>

      {/* Hero Card */}
      <div style={{
        background: 'linear-gradient(135deg, #1a1040 0%, #0f1730 50%, #0a1628 100%)',
        borderRadius: '20px',
        padding: '32px',
        border: '1px solid rgba(255,255,255,0.08)',
        display: 'flex',
        justify-content: 'space-between',
        align-items: 'center',
        marginBottom: '32px'
      }}>
        <div>
          <h2 style={{ fontSize: '28px', fontWeight: 800, margin: '0 0 8px 0' }}>Career Readiness</h2>
          <p style={{ color: '#94a3b8', margin: '0 0 16px 0', fontSize: '14px' }}>Operation: Maximum Package (AI/LLM Engineer)</p>
          <div style={{ display: 'flex', gap: '8px' }}>
            <span style={{ background: 'rgba(255,255,255,0.06)', padding: '6px 12px', borderRadius: '100px', fontSize: '12px' }}>🎯 Target: AI/LLM Engineer</span>
            <span style={{ background: 'rgba(255,255,255,0.06)', padding: '6px 12px', borderRadius: '100px', fontSize: '12px' }}>📅 12-Week Battle Plan</span>
            <span style={{ background: 'rgba(255,255,255,0.06)', padding: '6px 12px', borderRadius: '100px', fontSize: '12px' }}>💰 $230K-$600K+ TC</span>
          </div>
        </div>
        <div style={{ textAlign: 'center', minWidth: '120px' }}>
          <div style={{ fontSize: '48px', fontWeight: 900, color: '#818cf8' }}>{readinessScore}%</div>
          <div style={{ fontSize: '12px', color: '#64748b' }}>Readiness Index</div>
        </div>
      </div>

      {/* Grid Features */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: '16px', marginBottom: '32px' }}>
        <div style={{ background: '#16161f', padding: '20px', borderRadius: '12px', border: '1px solid rgba(148,163,184,0.08)' }}>
          <div style={{ fontSize: '24px', marginBottom: '8px' }}>🔍</div>
          <h3 style={{ margin: '0 0 4px 0', fontSize: '16px' }}>Automated Job Research</h3>
          <p style={{ margin: 0, color: '#94a3b8', fontSize: '13px' }}>Discovered <strong>{jobCount}</strong> matching AI/LLM job postings in background.</p>
        </div>
        <div style={{ background: '#16161f', padding: '20px', borderRadius: '12px', border: '1px solid rgba(148,163,184,0.08)' }}>
          <div style={{ fontSize: '24px', marginBottom: '8px' }}>🏗️</div>
          <h3 style={{ margin: '0 0 4px 0', fontSize: '16px' }}>Portfolio Progress</h3>
          <p style={{ margin: 0, color: '#94a3b8', fontSize: '13px' }}>IntelliRAG (40%), AgentForge (25%), TuneLab (20%).</p>
        </div>
        <div style={{ background: '#16161f', padding: '20px', borderRadius: '12px', border: '1px solid rgba(148,163,184,0.08)' }}>
          <div style={{ fontSize: '24px', marginBottom: '8px' }}>⚡</div>
          <h3 style={{ margin: '0 0 4px 0', fontSize: '16px' }}>Scheduled Background Engine</h3>
          <p style={{ margin: 0, color: '#94a3b8', fontSize: '13px' }}>GitHub Actions Cron runs research workflows daily at 08:00 UTC.</p>
        </div>
      </div>

      {/* Deployment Guide */}
      <div style={{ background: '#111118', padding: '24px', borderRadius: '16px', border: '1px solid rgba(129,140,248,0.2)' }}>
        <h3 style={{ margin: '0 0 12px 0', fontSize: '18px', color: '#818cf8' }}>🚀 How to Deploy to Vercel & Supabase (5-Minute Guide)</h3>
        <ol style={{ margin: 0, paddingLeft: '20px', color: '#94a3b8', fontSize: '14px', lineHeight: '1.8' }}>
          <li><strong>Supabase:</strong> Create a free database at <a href="https://supabase.com" target="_blank" style={{ color: '#60a5fa' }}>supabase.com</a> and paste the SQL in <code>schema.sql</code> inside the SQL Editor.</li>
          <li><strong>GitHub:</strong> Push this workspace repository to your GitHub account.</li>
          <li><strong>Vercel:</strong> Import the repository on <a href="https://vercel.com" target="_blank" style={{ color: '#60a5fa' }}>vercel.com</a> (Set root directory to <code>careerai-web</code>). Add <code>NEXT_PUBLIC_SUPABASE_URL</code> and <code>NEXT_PUBLIC_SUPABASE_ANON_KEY</code> env vars.</li>
          <li><strong>Background Research Secrets:</strong> In GitHub Repository → Settings → Secrets, add <code>SUPABASE_URL</code> and <code>SUPABASE_SERVICE_ROLE_KEY</code> to enable 24/7 automated research!</li>
        </ol>
      </div>
    </div>
  );
}
