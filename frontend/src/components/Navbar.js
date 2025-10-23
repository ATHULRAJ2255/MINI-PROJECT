import React from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './Navbar.css';

function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();

  const handleLogout = () => {
    logout();
  };

  const isActive = (path) => {
    return location.pathname === path ? 'active' : '';
  };

  return (
    <nav className="navbar">
      <div className="nav-container">
        <div className="nav-brand">
          <Link to="/">
            <span className="brand-icon">🩺</span>
            CKD Predict
          </Link>
        </div>

        <div className="nav-links">
          <Link 
            to="/" 
            className={`nav-link ${isActive('/')}`}
          >
            Dashboard
          </Link>
          <Link 
            to="/predict" 
            className={`nav-link ${isActive('/predict')}`}
          >
            Predict
          </Link>
          <Link 
            to="/history" 
            className={`nav-link ${isActive('/history')}`}
          >
            History
          </Link>
        </div>

        <div className="nav-user">
          <span className="user-greeting">Hello, {user?.name}</span>
          <button onClick={handleLogout} className="btn-logout"> 
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;