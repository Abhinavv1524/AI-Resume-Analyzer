import React from 'react';
import { RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar, ResponsiveContainer } from 'recharts';

const ScoreBreakdown = ({ result }) => {
  const breakdown = result.breakdown || {};
  
  const scores = [
    { name: 'Skill Match', value: result.skill_match_score || 0, color: '#6366F1', weight: breakdown.skill_match_weight || 25 },
    { name: 'Keyword Match', value: result.keyword_match_score || 0, color: '#10B981', weight: breakdown.keyword_match_weight || 20 },
    { name: 'Semantic', value: result.semantic_similarity || 0, color: '#EC4899', weight: breakdown.semantic_similarity_weight || 20 },
    { name: 'Experience', value: result.experience_score || 0, color: '#F59E0B', weight: breakdown.experience_weight || 15 },
    { name: 'Education', value: result.education?.score || 70, color: '#8B5CF6', weight: breakdown.education_weight || 10 },
    { name: 'Content', value: result.content_quality?.score || 70, color: '#3B82F6', weight: breakdown.content_quality_weight || 10 },
  ];

  const radarData = scores.map(s => ({
    subject: s.name,
    score: s.value,
    fullMark: 100
  }));

  const experience = result.experience || {};
  const education = result.education || {};

  return (
    <div className="card">
      <div className="card-header">
        <h2 className="card-title">Detailed Score Breakdown</h2>
      </div>
      
      <div className="grid grid-2" style={{ gap: '2rem', alignItems: 'center' }}>
        <div style={{ height: '250px' }}>
          <ResponsiveContainer width="100%" height="100%">
            <RadarChart data={radarData}>
              <PolarGrid stroke="#E2E8F0" />
              <PolarAngleAxis dataKey="subject" tick={{ fontSize: 11, fill: '#64748B' }} />
              <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 10, fill: '#94A3B8' }} />
              <Radar
                name="Score"
                dataKey="score"
                stroke="#6366F1"
                fill="#6366F1"
                fillOpacity={0.3}
                strokeWidth={2}
              />
            </RadarChart>
          </ResponsiveContainer>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {scores.map((score) => (
            <div key={score.name}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.375rem' }}>
                <span style={{ fontSize: '0.875rem', fontWeight: 500 }}>
                  {score.name}
                </span>
                <span style={{ fontSize: '0.875rem', fontWeight: 700, color: score.color }}>
                  {score.value.toFixed(1)}%
                </span>
              </div>
              <div className="progress-bar">
                <div 
                  className="progress-fill" 
                  style={{ 
                    width: `${score.value}%`, 
                    background: `linear-gradient(90deg, ${score.color} 0%, ${score.color}99 100%)`
                  }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="section-divider"></div>

      <div className="grid grid-2" style={{ gap: '1rem' }}>
        <div style={{ padding: '1rem', background: 'var(--border-light)', borderRadius: '10px' }}>
          <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
            Experience Level
          </div>
          <div style={{ fontWeight: 600, textTransform: 'capitalize' }}>
            {experience.job_level || 'Mid-level'}
          </div>
          <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
            {experience.resume_years || 0} years (Required: {experience.required_years || 'N/A'})
          </div>
        </div>

        <div style={{ padding: '1rem', background: 'var(--border-light)', borderRadius: '10px' }}>
          <div style={{ fontSize: '0.8125rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: '0.5rem' }}>
            Education
          </div>
          <div style={{ fontWeight: 600 }}>
            {education.matched_degrees?.length > 0 ? education.matched_degrees.join(', ') : 'Check requirements'}
          </div>
          {education.certifications?.length > 0 && (
            <div style={{ fontSize: '0.8125rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
              Certifications: {education.certifications.slice(0, 2).join(', ')}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ScoreBreakdown;
