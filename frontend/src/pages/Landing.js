import React from 'react';
import { Link } from 'react-router-dom';
import { FileText, Zap, TrendingUp, Shield, ArrowRight } from 'lucide-react';

const Landing = () => {
  return (
    <div>
      <nav className="navbar">
        <div className="navbar-content">
          <a href="/" className="logo">
            <FileText size={24} />
            AI Resume Analyzer
          </a>
          <div className="nav-links">
            <Link to="/login" className="nav-link">Login</Link>
            <Link to="/register" className="btn btn-primary">Get Started</Link>
          </div>
        </div>
      </nav>

      <div style={{ padding: '4rem 2rem', textAlign: 'center', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white' }}>
        <h1 style={{ fontSize: '3rem', fontWeight: 700, marginBottom: '1rem' }}>
          Analyze Your Resume with AI
        </h1>
        <p style={{ fontSize: '1.25rem', opacity: 0.9, maxWidth: '600px', margin: '0 auto 2rem' }}>
          Get instant ATS scores, skill matching, and actionable suggestions to improve your resume
        </p>
        <Link to="/register" className="btn" style={{ background: 'white', color: '#667eea', fontSize: '1.125rem', padding: '1rem 2rem' }}>
          Analyze Now <ArrowRight size={20} />
        </Link>
      </div>

      <div style={{ maxWidth: '1200px', margin: '0 auto', padding: '4rem 2rem' }}>
        <h2 style={{ fontSize: '2rem', fontWeight: 700, textAlign: 'center', marginBottom: '3rem' }}>
          Key Features
        </h2>
        
        <div className="grid grid-3">
          <div className="card" style={{ textAlign: 'center' }}>
            <div style={{ width: '60px', height: '60px', borderRadius: '50%', background: 'rgba(59, 130, 246, 0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem' }}>
              <Zap size={28} color="var(--primary)" />
            </div>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '0.5rem' }}>Instant Analysis</h3>
            <p style={{ color: 'var(--text-secondary)' }}>
              Get comprehensive resume analysis in seconds using advanced NLP
            </p>
          </div>

          <div className="card" style={{ textAlign: 'center' }}>
            <div style={{ width: '60px', height: '60px', borderRadius: '50%', background: 'rgba(16, 185, 129, 0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem' }}>
              <TrendingUp size={28} color="var(--secondary)" />
            </div>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '0.5rem' }}>ATS Scoring</h3>
            <p style={{ color: 'var(--text-secondary)' }}>
              Know exactly how your resume performs against ATS systems
            </p>
          </div>

          <div className="card" style={{ textAlign: 'center' }}>
            <div style={{ width: '60px', height: '60px', borderRadius: '50%', background: 'rgba(245, 158, 11, 0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem' }}>
              <Shield size={28} color="var(--warning)" />
            </div>
            <h3 style={{ fontSize: '1.25rem', fontWeight: 600, marginBottom: '0.5rem' }}>Smart Suggestions</h3>
            <p style={{ color: 'var(--text-secondary)' }}>
              Receive actionable recommendations to improve your chances
            </p>
          </div>
        </div>
      </div>

      <div style={{ background: 'var(--surface)', padding: '4rem 2rem' }}>
        <div style={{ maxWidth: '800px', margin: '0 auto', textAlign: 'center' }}>
          <h2 style={{ fontSize: '2rem', fontWeight: 700, marginBottom: '1rem' }}>
            Ready to boost your career?
          </h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>
            Join thousands of job seekers who have improved their resumes with our AI-powered analyzer
          </p>
          <Link to="/register" className="btn btn-primary" style={{ fontSize: '1.125rem', padding: '1rem 2rem' }}>
            Create Free Account
          </Link>
        </div>
      </div>

      <footer style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-secondary)', borderTop: '1px solid var(--border)' }}>
        <p>AI Resume Analyzer & ATS Score System</p>
      </footer>
    </div>
  );
};

export default Landing;
