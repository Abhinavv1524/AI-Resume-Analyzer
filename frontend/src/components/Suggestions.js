import React from 'react';
import { Lightbulb, AlertTriangle, CheckCircle, Target, Zap, ArrowRight } from 'lucide-react';

const Suggestions = ({ suggestions }) => {
  if (!suggestions || suggestions.length === 0) {
    return (
      <div className="card">
        <div className="card-header">
          <h2 className="card-title">
            <Lightbulb size={20} color="var(--warning)" />
            Improvement Suggestions
          </h2>
        </div>
        <div className="empty-state">
          <div className="empty-state-icon" style={{ background: 'rgba(16, 185, 129, 0.1)', color: 'var(--success)' }}>
            <CheckCircle size={32} />
          </div>
          <p style={{ fontWeight: 600, marginTop: '1rem' }}>Looking good!</p>
          <p>No major improvements needed. Your resume is well-optimized.</p>
        </div>
      </div>
    );
  }

  const getPriorityColor = (priority) => {
    if (priority >= 9) return 'high';
    if (priority >= 7) return 'medium';
    return 'low';
  };

  const getPriorityIcon = (priority) => {
    if (priority >= 9) return <AlertTriangle size={14} />;
    if (priority >= 7) return <Target size={14} />;
    return <Zap size={14} />;
  };

  const highPriority = suggestions.filter(s => s.priority >= 8);
  const mediumPriority = suggestions.filter(s => s.priority >= 6 && s.priority < 8);
  const lowPriority = suggestions.filter(s => s.priority < 6);

  return (
    <div className="card">
      <div className="card-header">
        <h2 className="card-title">
          <Lightbulb size={20} color="var(--warning)" />
          Improvement Suggestions
        </h2>
        <p className="card-subtitle">
          {highPriority.length} high priority, {mediumPriority.length} medium priority actions
        </p>
      </div>

      {highPriority.length > 0 && (
        <div style={{ marginBottom: '1.5rem' }}>
          <h4 style={{ 
            fontSize: '0.875rem', 
            fontWeight: 700, 
            marginBottom: '1rem',
            color: 'var(--danger)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            textTransform: 'uppercase',
            letterSpacing: '0.5px'
          }}>
            <AlertTriangle size={16} />
            High Priority - Action Required
          </h4>
          {highPriority.map((suggestion, i) => (
            <div key={`high-${i}`} className="suggestion-item" style={{ borderLeftColor: 'var(--danger)' }}>
              <div className="suggestion-header">
                <span className="suggestion-title">{suggestion.title}</span>
                <span className={`suggestion-priority ${getPriorityColor(suggestion.priority)}`}>
                  {getPriorityIcon(suggestion.priority)}
                  {suggestion.impact || 'High'}
                </span>
              </div>
              <p className="suggestion-description">{suggestion.description}</p>
              {suggestion.action && (
                <div className="suggestion-action">
                  <strong>Action: </strong>{suggestion.action}
                </div>
              )}
              {suggestion.specific_help && (
                <div style={{ marginTop: '0.75rem', fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
                  <strong style={{ color: 'var(--accent-primary)' }}>How to add:</strong> {suggestion.specific_help}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {mediumPriority.length > 0 && (
        <div style={{ marginBottom: '1.5rem' }}>
          <h4 style={{ 
            fontSize: '0.875rem', 
            fontWeight: 700, 
            marginBottom: '1rem',
            color: 'var(--warning)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            textTransform: 'uppercase',
            letterSpacing: '0.5px'
          }}>
            <Target size={16} />
            Medium Priority - Recommended
          </h4>
          {mediumPriority.map((suggestion, i) => (
            <div key={`medium-${i}`} className="suggestion-item" style={{ borderLeftColor: 'var(--warning)' }}>
              <div className="suggestion-header">
                <span className="suggestion-title">{suggestion.title}</span>
                <span className={`suggestion-priority ${getPriorityColor(suggestion.priority)}`}>
                  {suggestion.category}
                </span>
              </div>
              <p className="suggestion-description">{suggestion.description}</p>
              {suggestion.action && (
                <div className="suggestion-action">
                  <strong>Action: </strong>{suggestion.action}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {lowPriority.length > 0 && (
        <div>
          <h4 style={{ 
            fontSize: '0.875rem', 
            fontWeight: 700, 
            marginBottom: '1rem',
            color: 'var(--text-muted)',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            textTransform: 'uppercase',
            letterSpacing: '0.5px'
          }}>
            <Zap size={16} />
            Additional Tips
          </h4>
          {lowPriority.slice(0, 3).map((suggestion, i) => (
            <div key={`low-${i}`} className="suggestion-item" style={{ borderLeftColor: 'var(--text-muted)' }}>
              <div className="suggestion-header">
                <span className="suggestion-title">{suggestion.title}</span>
                <span className={`suggestion-priority ${getPriorityColor(suggestion.priority)}`}>
                  {suggestion.category}
                </span>
              </div>
              <p className="suggestion-description">{suggestion.description}</p>
            </div>
          ))}
        </div>
      )}

      <div className="section-divider"></div>

      <div style={{ 
        padding: '1.5rem', 
        background: 'rgba(59, 130, 246, 0.1)', 
        borderRadius: 'var(--radius-lg)',
        display: 'flex',
        gap: '1rem',
        alignItems: 'flex-start',
        border: '1px solid rgba(59, 130, 246, 0.2)'
      }}>
        <div style={{ color: 'var(--info)', flexShrink: 0 }}>
          <Zap size={28} />
        </div>
        <div>
          <h4 style={{ fontWeight: 700, marginBottom: '0.5rem', color: 'var(--info)' }}>
            Quick Tip
          </h4>
          <p style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
            Tailoring your resume for each job application can increase your chances by up to 40%. 
            Focus on matching the keywords and skills mentioned in the job description.
          </p>
        </div>
      </div>
    </div>
  );
};

export default Suggestions;
