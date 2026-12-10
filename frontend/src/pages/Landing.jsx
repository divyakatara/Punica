import React from 'react';
import { Link } from 'react-router-dom';
import AppFooter from '../components/AppFooter.jsx';
import AppNavbar from '../components/AppNavbar.jsx';
import '../styles/marketing.css';

const features = [
  {
    title: 'Routine rhythm',
    text: 'Keep morning and night steps visible, calm, and easy to repeat.',
  },
  {
    title: 'Skin pattern logs',
    text: 'Track symptoms, mood, digestion, habits, and food without turning it into homework.',
  },
  {
    title: 'Ingredient awareness',
    text: 'Prepare for conflict checks between products as your cabinet grows.',
  },
];

export default function Landing() {
  return (
    <div className="marketing-page">
      <AppNavbar />

      <main>
        <section className="hero-section">
          <div className="hero-copy">
            <p className="eyebrow">AI-powered skincare assistant</p>
            <h1>GlowGuide</h1>
            <p className="hero-text">
              A gentle daily companion for routines, skin notes, habit patterns, and future AI skincare insights.
            </p>
            <div className="hero-actions">
              <Link className="primary-button" to="/signup">Create my routine</Link>
              <Link className="secondary-button" to="/login">I already have an account</Link>
            </div>
          </div>

          <div className="phone-preview" aria-label="GlowGuide app preview">
            <div className="phone-top">
              <span>Today</span>
              <strong>78%</strong>
            </div>
            <div className="routine-card">
              <span className="mini-label">Morning ritual</span>
              <h2>Cleanse, calm, protect</h2>
              <div className="routine-steps">
                <span className="step-pill step-pill--done">Cleanser</span>
                <span className="step-pill step-pill--done">Serum</span>
                <span className="step-pill">SPF</span>
              </div>
            </div>
            <div className="insight-card">
              <span>Soft insight</span>
              <p>Your glow streak improves when sleep and hydration are logged together.</p>
            </div>
          </div>
        </section>

        <section className="features-section" aria-label="GlowGuide features">
          {features.map(feature => (
            <article className="feature-card" key={feature.title}>
              <span className="feature-dot" />
              <h2>{feature.title}</h2>
              <p>{feature.text}</p>
            </article>
          ))}
        </section>

        <section className="cta-band">
          <div>
            <p className="eyebrow">Start with the basics</p>
            <h2>Build a profile, then land in your dashboard.</h2>
          </div>
          <Link className="primary-button" to="/signup">Begin onboarding</Link>
        </section>
      </main>

      <AppFooter />
    </div>
  );
}
