import React from 'react';
import { CheckCircle, XCircle, TrendingUp, Target, Award } from 'lucide-react';

const SkillsAnalysis = ({ result }) => {
  const matchedSkills = result.matched_skills || [];
  const missingSkills = result.missing_skills || [];
  const skillMatch = result.skill_match || {};
  const topMatched = result.top_matched_skills || [];
  const criticalMissing = result.critical_missing_skills || [];

  return (
    <div className="card">
      <div className="card-header">
        <h2 className="card-title">
          <Target size={20} style={{ color: 'var(--primary)' }} />
          Skills Analysis
        </h2>
        <p className="card-subtitle">
          {skillMatch.match_count || 0} of {skillMatch.total_required || 0} required skills matched
        </p>
      </div>

      {topMatched.length > 0 && (
        <div style={{ marginBottom: '1.5rem' }}>
          <h4 style={{ 
            fontSize: '0.875rem', 
            fontWeight: 600, 
            marginBottom: '0.75rem',
            color: 'var(--secondary)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <Award size={16} />
            Top Matched Skills
          </h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {topMatched.map((skill, i) => (
              <span key={i} className="skill-tag skill-match">
                <CheckCircle size={12} />
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      {criticalMissing.length > 0 && (
        <div style={{ marginBottom: '1.5rem' }}>
          <h4 style={{ 
            fontSize: '0.875rem', 
            fontWeight: 600, 
            marginBottom: '0.75rem',
            color: 'var(--danger)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <XCircle size={16} />
            Critical Missing Skills
          </h4>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
            {criticalMissing.map((skill, i) => (
              <span key={i} className="skill-tag skill-missing">
                <XCircle size={12} />
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="section-divider"></div>

      <div style={{ marginBottom: '1.5rem' }}>
        <h4 style={{ 
          fontSize: '0.875rem', 
          fontWeight: 600, 
          marginBottom: '0.75rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <CheckCircle size={16} style={{ color: 'var(--secondary)' }} />
          All Matched Skills ({matchedSkills.length})
        </h4>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.375rem' }}>
          {matchedSkills.length > 0 ? (
            matchedSkills.map((skill, i) => (
              <span 
                key={i} 
                style={{ 
                  padding: '0.25rem 0.625rem',
                  background: 'rgba(16, 185, 129, 0.08)',
                  color: 'var(--secondary)',
                  borderRadius: '50px',
                  fontSize: '0.8125rem',
                  fontWeight: 500
                }}
              >
                {skill}
              </span>
            ))
          ) : (
            <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem' }}>
              No matching skills found
            </p>
          )}
        </div>
      </div>

      <div>
        <h4 style={{ 
          fontSize: '0.875rem', 
          fontWeight: 600, 
          marginBottom: '0.75rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <XCircle size={16} style={{ color: 'var(--danger)' }} />
          Missing Skills ({missingSkills.length})
        </h4>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.375rem' }}>
          {missingSkills.length > 0 ? (
            missingSkills.slice(0, 15).map((skill, i) => (
              <span 
                key={i} 
                style={{ 
                  padding: '0.25rem 0.625rem',
                  background: 'rgba(239, 68, 68, 0.08)',
                  color: 'var(--danger)',
                  borderRadius: '50px',
                  fontSize: '0.8125rem',
                  fontWeight: 500
                }}
              >
                {skill}
              </span>
            ))
          ) : (
            <p style={{ color: 'var(--secondary)', fontSize: '0.875rem', fontWeight: 500 }}>
              All required skills matched! Great job!
            </p>
          )}
        </div>
        {missingSkills.length > 15 && (
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.8125rem', marginTop: '0.5rem' }}>
            +{missingSkills.length - 15} more missing skills
          </p>
        )}
      </div>
    </div>
  );
};

export default SkillsAnalysis;
