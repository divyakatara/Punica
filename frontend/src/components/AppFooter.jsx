import React from 'react';
import { Link } from 'react-router-dom';
import '../styles/marketing.css';

export default function AppFooter() {
  return (
    <footer className="site-footer">
      <div>
        <Link className="footer-brand" to="/">GlowGuide</Link>
        <p>Skincare routines, daily patterns, and gentle consistency in one soft place.</p>
      </div>
      <span>Made for calm, consistent skin care.</span>
    </footer>
  );
}
