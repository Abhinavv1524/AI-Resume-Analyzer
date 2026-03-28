import React, { useState } from 'react';
import api from '../utils/api';
import { Wand2, Copy, Check, FileText, Lightbulb, Plus, ChevronDown, ChevronUp } from 'lucide-react';

const CVAdditions = ({ analysisId }) => {
  const [additions, setAdditions] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [copied, setCopied] = useState('');
  const [expandedSections, setExpandedSections] = useState({});

  const fetchAdditions = async () => {
    setLoading(true);
    setError('');
    try {
      const response = await api.get(`/analyze/${analysisId}/cv_additions/`);
      setAdditions(response.data);
    } catch (err) {
      setError('Failed to generate CV additions');
    } finally {
      setLoading(false);
    }
  };

  const copyToClipboard = (text, key) => {
    navigator.clipboard.writeText(text);
    setCopied(key);
    setTimeout(() => setCopied(''), 2000);
  };

  const toggleSection = (key) => {
    setExpandedSections(prev => ({
      ...prev,
      [key]: !prev[key]
    }));
  };

  return (
    <div className="card" style={{ marginTop: '1.5rem' }}>
      <div className="card-header">
        <h2 className="card-title">
          <Wand2 size={20} />
          CV Additions - What to Add
        </h2>
        <p className="card-subtitle">Get specific content to add to your resume based on the job description</p>
      </div>

      {!additions ? (
        <div style={{ textAlign: 'center', padding: '2rem' }}>
          <button 
            className="btn btn-primary"
            onClick={fetchAdditions}
            disabled={loading}
            style={{ padding: '1rem 2rem' }}
          >
            {loading ? (
              <>
                <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }}></div>
                Generating...
              </>
            ) : (
              <>
                <Wand2 size={20} />
                Generate CV Additions
              </>
            )}
          </button>
          {error && (
            <p style={{ color: 'var(--danger)', marginTop: '1rem' }}>{error}</p>
          )}
        </div>
      ) : (
        <div className="fade-in">
          {additions.complete_summary && additions.complete_summary.length > 0 && (
            <div style={{ marginBottom: '1.5rem' }}>
              <h4 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <FileText size={18} color="var(--accent-primary)" />
                Professional Summary Templates
              </h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {additions.complete_summary.map((summary, i) => (
                  <div key={i} style={{ 
                    padding: '1rem', 
                    background: 'rgba(99, 102, 241, 0.05)',
                    borderRadius: 'var(--radius)',
                    border: '1px solid rgba(99, 102, 241, 0.2)'
                  }}>
                    <p style={{ fontSize: '0.875rem', lineHeight: '1.7', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
                      {summary}
                    </p>
                    <button 
                      className="btn btn-secondary"
                      style={{ padding: '0.5rem 1rem', fontSize: '0.8125rem' }}
                      onClick={() => copyToClipboard(summary, `summary-${i}`)}
                    >
                      {copied === `summary-${i}` ? <Check size={14} /> : <Copy size={14} />}
                      {copied === `summary-${i}` ? 'Copied!' : 'Copy'}
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {additions.skill_additions && additions.skill_additions.length > 0 && (
            <div style={{ marginBottom: '1.5rem' }}>
              <h4 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Plus size={18} color="var(--success)" />
                Skills to Add
              </h4>
              <div style={{ display: 'grid', gap: '0.75rem' }}>
                {additions.skill_additions.map((skill, i) => (
                  <div key={i} style={{ 
                    padding: '1rem',
                    background: 'rgba(16, 185, 129, 0.05)',
                    borderRadius: 'var(--radius)',
                    border: '1px solid rgba(16, 185, 129, 0.2)'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                      <span style={{ fontWeight: 600 }}>{skill.skill}</span>
                      <span style={{ 
                        fontSize: '0.75rem', 
                        padding: '0.25rem 0.75rem',
                        borderRadius: '50px',
                        background: skill.priority === 'High' ? 'rgba(239, 68, 68, 0.2)' : 'rgba(245, 158, 11, 0.2)',
                        color: skill.priority === 'High' ? 'var(--danger)' : 'var(--warning)'
                      }}>
                        {skill.priority}
                      </span>
                    </div>
                    <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
                      <strong>Where to add:</strong> {skill.how_to_add}
                    </p>
                    <div className="code-block" style={{ fontSize: '0.75rem' }}>
                      {skill.example}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {additions.bullet_suggestions && additions.bullet_suggestions.length > 0 && (
            <div style={{ marginBottom: '1.5rem' }}>
              <h4 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <Lightbulb size={18} color="var(--warning)" />
                Bullet Point Suggestions
              </h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {additions.bullet_suggestions.map((bullet, i) => (
                  <div key={i} style={{ 
                    padding: '1rem',
                    background: 'rgba(245, 158, 11, 0.05)',
                    borderRadius: 'var(--radius)',
                    border: '1px solid rgba(245, 158, 11, 0.2)'
                  }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                      <h5 style={{ fontWeight: 600, marginBottom: '0.5rem' }}>{bullet.title}</h5>
                      <button 
                        className="btn btn-secondary"
                        style={{ padding: '0.375rem 0.75rem', fontSize: '0.75rem' }}
                        onClick={() => copyToClipboard(bullet.template, `bullet-${i}`)}
                      >
                        {copied === `bullet-${i}` ? <Check size={14} /> : <Copy size={14} />}
                        {copied === `bullet-${i}` ? 'Copied' : 'Copy'}
                      </button>
                    </div>
                    <div className="code-block" style={{ whiteSpace: 'pre-wrap' }}>
                      {bullet.template}
                    </div>
                    <p style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', marginTop: '0.5rem', fontStyle: 'italic' }}>
                      {bullet.context}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {additions.keyword_phrases && additions.keyword_phrases.length > 0 && (
            <div style={{ marginBottom: '1.5rem' }}>
              <h4 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '1rem' }}>
                Important Phrases to Include
              </h4>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                {additions.keyword_phrases.map((phrase, i) => (
                  <span key={i} style={{ 
                    padding: '0.5rem 1rem',
                    background: 'rgba(255, 255, 255, 0.05)',
                    borderRadius: '50px',
                    fontSize: '0.875rem',
                    border: '1px solid var(--border)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '0.5rem'
                  }}>
                    "{phrase.phrase}"
                    <button 
                      onClick={() => copyToClipboard(phrase.phrase, `phrase-${i}`)}
                      style={{ 
                        background: 'none', 
                        border: 'none', 
                        cursor: 'pointer',
                        padding: 0,
                        display: 'flex',
                        color: 'var(--text-muted)'
                      }}
                    >
                      {copied === `phrase-${i}` ? <Check size={12} /> : <Copy size={12} />}
                    </button>
                  </span>
                ))}
              </div>
            </div>
          )}

          <div style={{ textAlign: 'center', marginTop: '1.5rem' }}>
            <button 
              className="btn btn-secondary"
              onClick={() => setAdditions(null)}
            >
              Generate Again
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default CVAdditions;
