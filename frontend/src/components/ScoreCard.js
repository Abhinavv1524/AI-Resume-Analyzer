import React from 'react';
import { Award, ThumbsUp, ThumbsDown, Minus, TrendingUp, AlertTriangle } from 'lucide-react';

const ScoreCard = ({ result }) => {
  const score = result.ats_score;
  
  const getScoreColor = () => {
    if (score >= 80) return '#10b981';
    if (score >= 60) return '#f59e0b';
    return '#ef4444';
  };

  const getGrade = () => {
    if (score >= 90) return 'A+';
    if (score >= 85) return 'A';
    if (score >= 80) return 'A-';
    if (score >= 75) return 'B+';
    if (score >= 70) return 'B';
    if (score >= 65) return 'B-';
    if (score >= 60) return 'C+';
    if (score >= 55) return 'C';
    return 'D';
  };

  const getRecommendation = () => {
    if (score >= 85) return 'Highly Recommended - Excellent match! Your resume strongly aligns with this position.';
    if (score >= 75) return 'Strong Candidate - Good match with minor improvements possible.';
    if (score >= 65) return 'Consider - Solid foundation, address gaps for stronger alignment.';
    if (score >= 55) return 'Borderline - Review highlighted gaps and consider revisions.';
    return 'Needs Improvement - Significant gaps to address before applying.';
  };

  const getRecommendationIcon = () => {
    if (score >= 75) return <ThumbsUp size={20} />;
    if (score >= 55) return <Minus size={20} />;
    return <ThumbsDown size={20} />;
  };

  const strengths = result.strengths || [];
  const gaps = result.gaps || [];

  return (
    <div className="card fade-in">
      <div className="score-display">
        <div 
          className="score-circle"
          style={{ '--score': score, '--score-color': getScoreColor() }}
        >
          <div className="score-circle-bg"></div>
          <div className="score-circle-inner">
            <span className="score-value">
              {score.toFixed(1)}%
            </span>
            <span className="score-label">ATS Score</span>
          </div>
        </div>
        
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', justifyContent: 'center', marginBottom: '1.5rem' }}>
          <span 
            className="grade-badge" 
            style={{ background: getScoreColor() }}
          >
            <Award size={20} />
            Grade: {getGrade()}
          </span>
        </div>
        
        <div style={{ 
          maxWidth: '550px', 
          margin: '0 auto',
          padding: '1.25rem 1.5rem',
          background: score >= 75 ? 'rgba(16, 185, 129, 0.1)' : score >= 55 ? 'rgba(245, 158, 11, 0.1)' : 'rgba(239, 68, 68, 0.1)',
          borderRadius: 'var(--radius-lg)',
          display: 'flex',
          alignItems: 'center',
          gap: '1rem',
          border: `1px solid ${getScoreColor()}30`
        }}>
          <span style={{ color: getScoreColor() }}>
            {getRecommendationIcon()}
          </span>
          <p style={{ color: 'var(--text-primary)', fontWeight: 500, textAlign: 'left' }}>
            {getRecommendation()}
          </p>
        </div>
      </div>

      <div className="grid grid-2" style={{ marginTop: '2rem', padding: '0 1rem' }}>
        <div style={{ padding: '1.5rem', background: 'rgba(16, 185, 129, 0.05)', borderRadius: 'var(--radius)', border: '1px solid rgba(16, 185, 129, 0.2)' }}>
          <h3 style={{ 
            fontSize: '1rem', 
            fontWeight: 700, 
            marginBottom: '1rem',
            color: '#10b981',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <ThumbsUp size={18} />
            Strengths
          </h3>
          {strengths.length > 0 ? (
            <ul style={{ listStyle: 'none', fontSize: '0.875rem' }}>
              {strengths.map((strength, i) => (
                <li key={i} style={{ 
                  padding: '0.5rem 0', 
                  borderBottom: '1px solid rgba(255,255,255,0.05)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem'
                }}>
                  <span style={{ color: '#10b981' }}>✓</span>
                  {strength}
                </li>
              ))}
            </ul>
          ) : (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
              Good overall resume structure
            </p>
          )}
        </div>

        <div style={{ padding: '1.5rem', background: 'rgba(239, 68, 68, 0.05)', borderRadius: 'var(--radius)', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
          <h3 style={{ 
            fontSize: '1rem', 
            fontWeight: 700, 
            marginBottom: '1rem',
            color: '#ef4444',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <AlertTriangle size={18} />
            Areas to Improve
          </h3>
          {gaps.length > 0 ? (
            <ul style={{ listStyle: 'none', fontSize: '0.875rem' }}>
              {gaps.map((gap, i) => (
                <li key={i} style={{ 
                  padding: '0.5rem 0', 
                  borderBottom: '1px solid rgba(255,255,255,0.05)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem'
                }}>
                  <span style={{ color: '#ef4444' }}>!</span>
                  {gap}
                </li>
              ))}
            </ul>
          ) : (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.875rem' }}>
              Minor improvements possible
            </p>
          )}
        </div>
      </div>
    </div>
  );
};

export default ScoreCard;
