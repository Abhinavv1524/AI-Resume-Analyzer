import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../utils/api';
import FileUpload from '../components/FileUpload';
import ScoreCard from '../components/ScoreCard';
import ScoreBreakdown from '../components/ScoreBreakdown';
import SkillsAnalysis from '../components/SkillsAnalysis';
import Suggestions from '../components/Suggestions';
import CVAdditions from '../components/CVAdditions';
import { Sparkles, FileText, Briefcase, Wand2 } from 'lucide-react';

const Analyze = () => {
  const [file, setFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [resumeId, setResumeId] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const [activeTab, setActiveTab] = useState('analysis');
  const navigate = useNavigate();

  const handleFileSelect = (selectedFile) => {
    setFile(selectedFile);
    setError('');
    setResult(null);
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a resume file');
      return;
    }
    if (!jobDescription.trim() || jobDescription.length < 50) {
      setError('Please enter a job description (at least 50 characters)');
      return;
    }

    setUploading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('job_description', jobDescription);

      const response = await api.post('/resumes/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });

      setResumeId(response.data.id);
      analyzeResume(response.data.id);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to upload resume');
    } finally {
      setUploading(false);
    }
  };

  const analyzeResume = async (id) => {
    setLoading(true);
    setError('');

    try {
      const response = await api.post('/analyze/analyze/', {
        resume_id: id,
        job_description: jobDescription
      });

      setResult(response.data);
      setActiveTab('analysis');
    } catch (err) {
      setError(err.response?.data?.error || 'Analysis failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setFile(null);
    setJobDescription('');
    setResumeId(null);
    setError('');
    setActiveTab('analysis');
  };

  return (
    <div className="fade-in">
      <h1 style={{ fontSize: '2rem', fontWeight: 800, marginBottom: '2rem', display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
        <Sparkles size={28} color="var(--accent-primary)" />
        Analyze Your Resume
      </h1>

      {!result ? (
        <div className="grid grid-2">
          <div className="card">
            <div className="card-header">
              <h2 className="card-title">
                <FileText size={20} />
                Upload Resume
              </h2>
              <p className="card-subtitle">Upload your resume in PDF or DOCX format</p>
            </div>
            
            {error && (
              <div className="alert alert-error">
                {error}
              </div>
            )}
            
            <FileUpload 
              onFileSelect={handleFileSelect}
              file={file}
              setFile={setFile}
            />

            <div style={{ marginTop: '1.5rem', padding: '1rem', background: 'rgba(255, 255, 255, 0.03)', borderRadius: 'var(--radius)', border: '1px solid var(--border)' }}>
              <h4 style={{ fontSize: '0.875rem', fontWeight: 600, marginBottom: '0.75rem' }}>Tips for best results:</h4>
              <ul style={{ fontSize: '0.8125rem', color: 'var(--text-muted)', listStyle: 'disc', paddingLeft: '1.25rem' }}>
                <li>Use a clean, well-formatted resume</li>
                <li>Include specific achievements with numbers</li>
                <li>List all relevant technical skills</li>
              </ul>
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h2 className="card-title">
                <Briefcase size={20} />
                Job Description
              </h2>
              <p className="card-subtitle">Paste the complete job description for accurate analysis</p>
            </div>
            
            <div className="form-group">
              <label className="form-label">Paste job description here</label>
              <textarea
                className="form-input"
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
                placeholder={`Paste the complete job description here...

Example:
We are looking for a Senior Python Developer with:
- 5+ years of experience in Python
- Experience with Django or Flask
- Knowledge of PostgreSQL and Docker
- Strong problem-solving skills...`}
              />
              <div style={{ 
                display: 'flex', 
                justifyContent: 'space-between', 
                marginTop: '0.75rem',
                fontSize: '0.8125rem',
                color: jobDescription.length >= 50 ? 'var(--success)' : 'var(--text-muted)'
              }}>
                <span>{jobDescription.length} characters</span>
                <span>{jobDescription.length < 50 ? 'Minimum 50 required' : '✓ Ready to analyze'}</span>
              </div>
            </div>

            <button 
              className="btn btn-primary"
              onClick={handleUpload}
              disabled={!file || !jobDescription.trim() || jobDescription.length < 50 || uploading || loading}
              style={{ width: '100%', padding: '1rem' }}
            >
              {(uploading || loading) ? (
                <>
                  <div className="spinner" style={{ width: '20px', height: '20px', borderWidth: '2px' }}></div>
                  {uploading ? 'Uploading...' : 'Analyzing...'}
                </>
              ) : (
                <>
                  <Sparkles size={20} />
                  Analyze Resume
                </>
              )}
            </button>
          </div>
        </div>
      ) : (
        <div>
          <ScoreCard result={result} />
          
          <div className="tabs" style={{ marginTop: '2rem' }}>
            <button 
              className={`tab ${activeTab === 'analysis' ? 'active' : ''}`}
              onClick={() => setActiveTab('analysis')}
            >
              Detailed Analysis
            </button>
            <button 
              className={`tab ${activeTab === 'suggestions' ? 'active' : ''}`}
              onClick={() => setActiveTab('suggestions')}
            >
              Suggestions
            </button>
            <button 
              className={`tab ${activeTab === 'cv-add' ? 'active' : ''}`}
              onClick={() => setActiveTab('cv-add')}
            >
              <Wand2 size={16} style={{ marginRight: '0.5rem' }} />
              CV Additions
            </button>
          </div>

          {activeTab === 'analysis' && (
            <div className="fade-in">
              <div className="grid grid-2" style={{ marginTop: '1.5rem' }}>
                <ScoreBreakdown result={result} />
                <SkillsAnalysis result={result} />
              </div>
            </div>
          )}

          {activeTab === 'suggestions' && (
            <div className="fade-in" style={{ marginTop: '1.5rem' }}>
              <Suggestions suggestions={result.suggestions} />
            </div>
          )}

          {activeTab === 'cv-add' && (
            <div className="fade-in" style={{ marginTop: '1.5rem' }}>
              <CVAdditions analysisId={result.id} />
            </div>
          )}
          
          <div style={{ 
            display: 'flex', 
            justifyContent: 'center', 
            gap: '1rem', 
            marginTop: '2rem' 
          }}>
            <button 
              className="btn btn-secondary"
              onClick={handleReset}
            >
              Analyze Another Resume
            </button>
            <button 
              className="btn btn-primary"
              onClick={() => navigate('/history')}
            >
              View All History
            </button>
          </div>
        </div>
      )}

      {(uploading || loading) && (
        <div className="loading-spinner">
          <div className="spinner" style={{ width: '60px', height: '60px' }}></div>
          <p className="spinner-text">
            {uploading ? 'Uploading your resume...' : 'Analyzing with AI...'}
          </p>
          <p style={{ color: 'var(--text-muted)', marginTop: '0.5rem', fontSize: '0.875rem' }}>
            This may take a few moments
          </p>
        </div>
      )}
    </div>
  );
};

export default Analyze;
