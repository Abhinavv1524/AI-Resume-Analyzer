import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../utils/api';
import { FileText, TrendingUp, Clock, Target, Sparkles, ArrowRight, Zap } from 'lucide-react';

const Dashboard = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = React.useState({
    totalAnalyses: 0,
    averageScore: 0,
    recentAnalyses: []
  });
  const [loading, setLoading] = React.useState(true);

  React.useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const response = await api.get('/analyze/history/');
      const analyses = response.data;
      
      const avgScore = analyses.length > 0 
        ? analyses.reduce((sum, a) => sum + a.ats_score, 0) / analyses.length 
        : 0;

      setStats({
        totalAnalyses: analyses.length,
        averageScore: avgScore.toFixed(1),
        recentAnalyses: analyses.slice(0, 5)
      });
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 80) return '#10b981';
    if (score >= 60) return '#f59e0b';
    return '#ef4444';
  };

  const getGrade = (score) => {
    if (score >= 85) return 'A';
    if (score >= 75) return 'B';
    if (score >= 65) return 'C';
    return 'D';
  };

  if (loading) {
    return (
      <div className="loading-spinner">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="fade-in">
      <div className="hero-section">
        <h1 className="hero-title">
          Welcome back, {user?.first_name || user?.username}!
        </h1>
        <p className="hero-subtitle">
          Analyze your resume and get personalized AI-powered insights to land your dream job
        </p>
        <button 
          onClick={() => navigate('/analyze')}
          className="btn btn-primary"
          style={{ position: 'relative', fontSize: '1.125rem', padding: '1rem 2rem' }}
        >
          <Sparkles size={20} />
          Analyze Your Resume
          <ArrowRight size={20} />
        </button>
      </div>

      <div className="grid grid-4 stagger-children" style={{ marginBottom: '2rem' }}>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(99, 102, 241, 0.2)' }}>
            <FileText size={28} color="#6366f1" />
          </div>
          <div className="stat-value">{stats.totalAnalyses}</div>
          <div className="stat-label">Total Analyses</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(16, 185, 129, 0.2)' }}>
            <TrendingUp size={28} color="#10b981" />
          </div>
          <div className="stat-value">{stats.averageScore}%</div>
          <div className="stat-label">Average Score</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(245, 158, 11, 0.2)' }}>
            <Target size={28} color="#f59e0b" />
          </div>
          <div className="stat-value">85%</div>
          <div className="stat-label">Target Score</div>
        </div>
        
        <div className="stat-card">
          <div className="stat-icon" style={{ background: 'rgba(59, 130, 246, 0.2)' }}>
            <Zap size={28} color="#3b82f6" />
          </div>
          <div className="stat-value">24h</div>
          <div className="stat-label">Report Access</div>
        </div>
      </div>

      <div className="grid grid-2 stagger-children">
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">
              <Sparkles size={20} />
              Quick Actions
            </h2>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <button 
              onClick={() => navigate('/analyze')}
              className="btn btn-primary"
              style={{ width: '100%', padding: '1.25rem' }}
            >
              <Sparkles size={20} />
              Analyze New Resume
              <ArrowRight size={20} />
            </button>
            <button 
              onClick={() => navigate('/history')}
              className="btn btn-secondary"
              style={{ width: '100%' }}
            >
              View Full History
            </button>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Recent Analyses</h2>
          </div>
          {stats.recentAnalyses.length > 0 ? (
            <div>
              {stats.recentAnalyses.map((analysis, index) => (
                <div 
                  key={analysis.id} 
                  style={{ 
                    display: 'flex', 
                    alignItems: 'center', 
                    justifyContent: 'space-between',
                    padding: '1rem 0',
                    borderBottom: index < stats.recentAnalyses.length - 1 ? '1px solid var(--border)' : 'none'
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 600, marginBottom: '0.25rem' }}>
                      {analysis.resume_filename}
                    </div>
                    <div style={{ fontSize: '0.8125rem', color: 'var(--text-muted)' }}>
                      {new Date(analysis.created_at).toLocaleDateString('en-US', { 
                        month: 'short', 
                        day: 'numeric', 
                        year: 'numeric' 
                      })}
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ 
                      fontSize: '1.5rem', 
                      fontWeight: 800,
                      color: getScoreColor(analysis.ats_score) 
                    }}>
                      {analysis.ats_score.toFixed(1)}%
                    </div>
                    <span 
                      className="badge" 
                      style={{ 
                        background: `${getScoreColor(analysis.ats_score)}20`,
                        color: getScoreColor(analysis.ats_score),
                        padding: '0.25rem 0.75rem',
                        borderRadius: '50px',
                        fontSize: '0.75rem',
                        fontWeight: 600
                      }}
                    >
                      Grade {getGrade(analysis.ats_score)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-state-icon">
                <FileText size={32} />
              </div>
              <p style={{ color: 'var(--text-muted)' }}>No analyses yet</p>
              <button 
                onClick={() => navigate('/analyze')}
                className="btn btn-primary"
                style={{ marginTop: '1rem' }}
              >
                Analyze Your First Resume
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
