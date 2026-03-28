import React, { useEffect, useState } from 'react';
import api from '../utils/api';
import { History as HistoryIcon } from 'lucide-react';

const History = () => {
  const [analyses, setAnalyses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedAnalysis, setSelectedAnalysis] = useState(null);

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await api.get('/analyze/history/');
      setAnalyses(response.data);
    } catch (error) {
      console.error('Error fetching history:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchAnalysisDetail = async (id) => {
    try {
      const response = await api.get(`/analyze/${id}/result/`);
      setSelectedAnalysis(response.data);
    } catch (error) {
      console.error('Error fetching analysis detail:', error);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return 'var(--secondary)';
    if (score >= 60) return 'var(--warning)';
    return 'var(--danger)';
  };

  const getGradeColor = (score) => {
    if (score >= 90) return '#10B981';
    if (score >= 80) return '#10B981';
    if (score >= 70) return '#F59E0B';
    if (score >= 60) return '#F59E0B';
    return '#EF4444';
  };

  if (loading) {
    return (
      <div className="loading-spinner">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div>
      <h1 style={{ fontSize: '2rem', fontWeight: 700, marginBottom: '2rem' }}>
        <HistoryIcon size={28} style={{ verticalAlign: 'middle', marginRight: '0.5rem' }} />
        Analysis History
      </h1>

      {analyses.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem' }}>
            No analyses yet. Start by analyzing your first resume!
          </p>
        </div>
      ) : (
        <div className="card">
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '2px solid var(--border)' }}>
                  <th style={{ textAlign: 'left', padding: '1rem', color: 'var(--text-secondary)' }}>Resume</th>
                  <th style={{ textAlign: 'left', padding: '1rem', color: 'var(--text-secondary)' }}>Date</th>
                  <th style={{ textAlign: 'center', padding: '1rem', color: 'var(--text-secondary)' }}>ATS Score</th>
                  <th style={{ textAlign: 'center', padding: '1rem', color: 'var(--text-secondary)' }}>Grade</th>
                  <th style={{ textAlign: 'center', padding: '1rem', color: 'var(--text-secondary)' }}>Status</th>
                  <th style={{ textAlign: 'center', padding: '1rem', color: 'var(--text-secondary)' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {analyses.map((analysis) => (
                  <tr key={analysis.id} style={{ borderBottom: '1px solid var(--border)' }}>
                    <td style={{ padding: '1rem' }}>
                      <div style={{ fontWeight: 500 }}>{analysis.resume_filename}</div>
                      <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>
                        {analysis.job_description?.substring(0, 50)}...
                      </div>
                    </td>
                    <td style={{ padding: '1rem', color: 'var(--text-secondary)' }}>
                      {new Date(analysis.created_at).toLocaleDateString()}
                    </td>
                    <td style={{ padding: '1rem', textAlign: 'center' }}>
                      <span style={{ 
                        fontSize: '1.25rem', 
                        fontWeight: 700, 
                        color: getScoreColor(analysis.ats_score) 
                      }}>
                        {analysis.ats_score.toFixed(1)}%
                      </span>
                    </td>
                    <td style={{ padding: '1rem', textAlign: 'center' }}>
                      <span style={{ 
                        padding: '0.25rem 0.75rem', 
                        borderRadius: '12px', 
                        background: getGradeColor(analysis.ats_score),
                        color: 'white',
                        fontWeight: 600,
                        fontSize: '0.875rem'
                      }}>
                        {analysis.ats_score >= 90 ? 'A+' :
                         analysis.ats_score >= 80 ? 'A' :
                         analysis.ats_score >= 70 ? 'B+' :
                         analysis.ats_score >= 60 ? 'B' :
                         analysis.ats_score >= 50 ? 'C' : 'D'}
                      </span>
                    </td>
                    <td style={{ padding: '1rem', textAlign: 'center' }}>
                      <span style={{
                        padding: '0.25rem 0.75rem',
                        borderRadius: '12px',
                        background: analysis.status === 'completed' ? 'rgba(16, 185, 129, 0.1)' : 'rgba(245, 158, 11, 0.1)',
                        color: analysis.status === 'completed' ? 'var(--secondary)' : 'var(--warning)',
                        fontSize: '0.875rem'
                      }}>
                        {analysis.status}
                      </span>
                    </td>
                    <td style={{ padding: '1rem', textAlign: 'center' }}>
                      <button 
                        className="btn btn-secondary"
                        style={{ padding: '0.5rem 1rem', fontSize: '0.875rem' }}
                        onClick={() => fetchAnalysisDetail(analysis.id)}
                      >
                        View Details
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {selectedAnalysis && (
        <div 
          style={{ 
            position: 'fixed', 
            top: 0, 
            left: 0, 
            right: 0, 
            bottom: 0, 
            background: 'rgba(0,0,0,0.5)', 
            display: 'flex', 
            alignItems: 'center', 
            justifyContent: 'center',
            zIndex: 1000 
          }}
          onClick={() => setSelectedAnalysis(null)}
        >
          <div 
            className="card" 
            style={{ maxWidth: '800px', maxHeight: '80vh', overflow: 'auto', margin: '2rem' }}
            onClick={(e) => e.stopPropagation()}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
              <h2 style={{ fontSize: '1.5rem', fontWeight: 600 }}>{selectedAnalysis.resume_filename}</h2>
              <button 
                className="btn btn-secondary"
                onClick={() => setSelectedAnalysis(null)}
              >
                Close
              </button>
            </div>
            
            <div className="grid grid-2" style={{ marginBottom: '1.5rem' }}>
              <div style={{ textAlign: 'center', padding: '2rem', background: 'var(--background)', borderRadius: '12px' }}>
                <div style={{ fontSize: '3rem', fontWeight: 700, color: getScoreColor(selectedAnalysis.ats_score) }}>
                  {selectedAnalysis.ats_score.toFixed(1)}%
                </div>
                <div style={{ color: 'var(--text-secondary)' }}>Overall Score</div>
              </div>
              <div className="grid grid-2">
                <div style={{ padding: '1rem', background: 'var(--background)', borderRadius: '8px', textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 600 }}>{selectedAnalysis.skill_match_score.toFixed(0)}%</div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Skill Match</div>
                </div>
                <div style={{ padding: '1rem', background: 'var(--background)', borderRadius: '8px', textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 600 }}>{selectedAnalysis.keyword_match_score.toFixed(0)}%</div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Keyword Match</div>
                </div>
                <div style={{ padding: '1rem', background: 'var(--background)', borderRadius: '8px', textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 600 }}>{selectedAnalysis.experience_score.toFixed(0)}%</div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Experience</div>
                </div>
                <div style={{ padding: '1rem', background: 'var(--background)', borderRadius: '8px', textAlign: 'center' }}>
                  <div style={{ fontSize: '1.5rem', fontWeight: 600 }}>{selectedAnalysis.structure_score.toFixed(0)}%</div>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Structure</div>
                </div>
              </div>
            </div>

            {selectedAnalysis.matched_skills?.length > 0 && (
              <div style={{ marginBottom: '1.5rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: 600, marginBottom: '0.75rem' }}>Matched Skills</h3>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {selectedAnalysis.matched_skills.slice(0, 10).map((skill, i) => (
                    <span key={i} className="skill-tag skill-match">{skill}</span>
                  ))}
                </div>
              </div>
            )}

            {selectedAnalysis.missing_skills?.length > 0 && (
              <div style={{ marginBottom: '1.5rem' }}>
                <h3 style={{ fontSize: '1.125rem', fontWeight: 600, marginBottom: '0.75rem' }}>Missing Skills</h3>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {selectedAnalysis.missing_skills.slice(0, 10).map((skill, i) => (
                    <span key={i} className="skill-tag skill-missing">{skill}</span>
                  ))}
                </div>
              </div>
            )}

            {selectedAnalysis.suggestions?.length > 0 && (
              <div>
                <h3 style={{ fontSize: '1.125rem', fontWeight: 600, marginBottom: '0.75rem' }}>Suggestions</h3>
                {selectedAnalysis.suggestions.slice(0, 5).map((suggestion, i) => (
                  <div key={i} className="suggestion-item">
                    <div className="suggestion-title">{suggestion.title}</div>
                    <div className="suggestion-description">{suggestion.description}</div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default History;
