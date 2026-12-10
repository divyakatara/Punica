import React from 'react';
import { Link } from 'react-router-dom';
import { DisclaimerNote } from './ui/Feedback.jsx';

export default function AppFooter() {
  return (
    <footer className="site-footer">
      <div>
        <Link className="footer-brand" to="/">Punica</Link>
        <p>Routines, daily notes and your own skin patterns in one soft place.</p>
      </div>
      <DisclaimerNote className="site-footer__note" />
    </footer>
  );
}
