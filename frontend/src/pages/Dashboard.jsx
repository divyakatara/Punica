import React from 'react';
import { motion } from 'framer-motion';
import { api } from '../api/client.js';
import SeedCount from '../components/brand/SeedCount.jsx';
import ConflictList from '../components/ConflictList.jsx';
import Hero from '../components/dashboard/Hero.jsx';
import StreakPomegranate from '../components/StreakPomegranate.jsx';
import WeatherCard from '../components/WeatherCard.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import { DisclaimerNote, ErrorState, Skeleton } from '../components/ui/Feedback.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { affirmationFor } from '../data/affirmations.js';
import { useAsync } from '../hooks/useAsync.js';
import { formatDay, toISODate } from '../utils/dates.js';
import { CONFIDENCE, sentenceCase } from '../utils/insights.js';
import { stepsForSlot } from '../utils/routine.js';
import '../styles/dashboard.css';

const STAGGER = { show: { transition: { staggerChildren: 0.08 } } };
const RISE = { hidden: { opacity: 0, y: 18 }, show: { opacity: 1, y: 0 } };
/** Props that place a card in the bento grid and let it join the staggered entrance. */
const tile = (name) => ({ as: motion.section, variants: RISE, className: `bento__${name}` });

function greeting(hour = new Date().getHours()) {
  if (hour < 12) return 'Good morning';
  return hour < 18 ? 'Good afternoon' : 'Good evening';
}

async function loadToday(date) {
  const [streak, logs, shelf, routine, insights] = await Promise.all([
    api.get('/streak'),
    api.get(`/logs?start=${date}&end=${date}`),
    api.get('/shelf'),
    api.get(`/routine/${date}`),
    api.get('/insights/triggers'),
  ]);
  return { streak, log: logs[0], shelf, routine, insights };
}

function StreakCard({ streak }) {
  let message = streak.active_today ? 'Today is counted. Lovely.' : 'Check in or tick a step to keep it going.';
  if (streak.just_broken) message = `Your ${streak.previous}-day streak paused. Seeds grow back — today can be day one.`;
  else if (streak.current === 0 && !streak.active_today) message = 'Log something today to plant your first seed.';

  return (
    <Card label="Streak" accent {...tile('streak')}>
      <div className="streak-hero">
        <StreakPomegranate days={streak.current} />
        <p className="streak-hero__count">
          <span className="stat">{streak.current}</span>
          <span className="muted">{streak.current === 1 ? 'day' : 'days'} in a row</span>
        </p>
        <SeedCount value={streak.current} />
        <p className="muted">{message}</p>
        <ul className="streak-hero__facts">
          <li>
            Best {streak.longest}
            <SeedCount value={streak.longest} size={9} />
          </li>
          <li title="One freeze for every 7-day streak, up to 2. Used automatically on a missed day.">
            ❄️ {streak.freezes} streak {streak.freezes === 1 ? 'freeze' : 'freezes'}
            <SeedCount value={streak.freezes} total={2} size={9} />
          </li>
        </ul>
      </div>
    </Card>
  );
}

function RoutineCard({ shelf, routine }) {
  const slots = [['am', 'Morning'], ['pm', 'Evening']].map(([key, label]) => {
    const steps = stepsForSlot(shelf, key);
    const done = steps.filter((s) => routine[key].includes(s.product.id)).length;
    return { key, label, done, total: steps.length };
  });
  const empty = slots.every((s) => s.total === 0);

  return (
    <Card label="Today's routine" {...tile('routine')}>
      <div className="stack">
        {empty && <p className="muted">Add products to your shelf to build a routine.</p>}
        {!empty && slots.map((s) => (
          <div key={s.key}>
            <div className="row row--between"><strong>{s.label}</strong><span className="muted">{s.done}/{s.total}</span></div>
            <div className="routine-seeds" role="progressbar" aria-label={`${s.label} routine`} aria-valuemin={0}
              aria-valuemax={s.total} aria-valuenow={s.done}>
              {s.total > 0 && <SeedCount value={s.done} total={s.total} size={13} />}
            </div>
          </div>
        ))}
        <Button variant="secondary" to="/routine">Open routine</Button>
      </div>
    </Card>
  );
}

function PatternsCard({ insights }) {
  const [top] = insights.triggers;
  let title = 'Keep logging';
  let text = `${insights.logged_days} of ${insights.days_needed} days logged. Patterns need about two weeks.`;
  if (insights.ready) {
    title = top ? sentenceCase(top.label) : 'Take a look';
    text = top ? top.sentence : 'Open your case files to run a fresh look at your logs.';
  }
  return (
    <Card label="Your patterns" title={title} {...tile('patterns')}>
      <div className="stack">
        <p className="muted">{text}</p>
        {!insights.ready && <SeedCount value={insights.logged_days} total={insights.days_needed} />}
        {top && <p className="muted">{CONFIDENCE[top.confidence].label}. A pattern, not a diagnosis.</p>}
        <Button variant="secondary" to="/insights">Open case files</Button>
        {top && <DisclaimerNote />}
      </div>
    </Card>
  );
}

export default function Dashboard() {
  const { user } = useAuth();
  const today = toISODate();
  const { data, error, reload } = useAsync(() => loadToday(today), [today]);

  return (
    <div className="dashboard">
      <span className="blob blob--petal" aria-hidden="true" />
      <span className="blob blob--leaf" aria-hidden="true" />
      <span className="blob blob--cream" aria-hidden="true" />
      <Hero eyebrow={formatDay(today)} title={`${greeting()}, ${user.name || 'lovely'}.`} />
      {error && <ErrorState error={error} onRetry={reload} />}
      {!data && !error && <Skeleton lines={6} />}
      {data && (
        <motion.div className="bento" variants={STAGGER} initial="hidden" animate="show">
          <StreakCard streak={data.streak} />

          <Card label="Daily check-in" title={data.log?.checked_in_at ? 'Checked in ✓' : 'How is your skin?'} {...tile('checkin')}>
            <div className="stack">
              <p className="muted">
                {data.log?.checked_in_at ? 'Noted for today. You can still add to it.' : 'Under a minute, and it feeds your patterns.'}
              </p>
              <Button variant={data.log?.checked_in_at ? 'secondary' : 'primary'} to="/check-in">
                {data.log?.checked_in_at ? 'Edit check-in' : 'Check in now'}
              </Button>
            </div>
          </Card>

          <Card label="Today's seed of thought" {...tile('quote')}>
            <p className="quote">{affirmationFor(today)}</p>
          </Card>

          <RoutineCard shelf={data.shelf} routine={data.routine} />

          {data.routine.conflicts.length > 0 && (
            <Card label="Gentle heads-up" {...tile('wide')}>
              <ConflictList conflicts={data.routine.conflicts} />
            </Card>
          )}

          <WeatherCard {...tile('weather')} />

          <PatternsCard insights={data.insights} />
        </motion.div>
      )}
    </div>
  );
}
