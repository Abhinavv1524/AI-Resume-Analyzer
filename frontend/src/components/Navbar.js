import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { FileText, LogOut, History, LayoutDashboard } from 'lucide-react';

const Navbar = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <nav className="navbar">
      <div className="navbar-content">
        <Link to="/dashboard" className="logo">
          <FileText size={24} />
          AI Resume Analyzer
        </Link>
        
        <div className="nav-links">
          <Link to="/dashboard" className="nav-link">
            <LayoutDashboard size={18} style={{ marginRight: 4, verticalAlign: 'middle' }} />
            Dashboard
          </Link>
          <Link to="/history" className="nav-link">
            <History size={18} style={{ marginRight: 4, verticalAlign: 'middle' }} />
            History
          </Link>
          <span style={{ color: 'var(--text-secondary)' }}>
            {user?.username}
          </span>
          <button onClick={handleLogout} className="btn btn-secondary" style={{ padding: '0.5rem 1rem' }}>
            <LogOut size={18} />
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
