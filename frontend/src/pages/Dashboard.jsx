import React from 'react';
import AppNavbar from '../components/AppNavbar.jsx';
import { useApp } from '../context/AppContext.jsx';
import '../styles/dashboard.css';

export default function Dashboard() {
  const { user, profile, streak } = useApp();
  const displayName = profile?.name || user?.name || 'there';

  return (
    <div className="dashboard-page">
      <AppNavbar />

      <main className="dashboard-shell">
        <section className="dashboard-hero">
          <p className="eyebrow">Your glow space</p>
          <h1>Hi, {displayName}.</h1>
          <p>Keep your routine steady and your skin notes easy to revisit.</p>
        </section>

        <section className="dashboard-grid" aria-label="Dashboard overview">
          <article className="dashboard-card dashboard-card--accent">
            <span className="mini-label">Current streak</span>
            <strong>{streak || 0} days</strong>
            <p>Start logging routines to build consistency.</p>
          </article>

          <article className="dashboard-card">
            <span className="mini-label">Skin profile</span>
            <h2>{profile?.skinType || 'Ready after onboarding'}</h2>
            <p>{profile?.concerns?.length ? profile.concerns.join(', ') : 'Your selected concerns will appear here.'}</p>
          </article>

          <article className="dashboard-card">
            <span className="mini-label">Next step</span>
            <h2>Routine tracker</h2>
            <p>The full logging experience will be built after this navigation flow.</p>
          </article>
        </section>
      </main>
    </div>
  );
}
