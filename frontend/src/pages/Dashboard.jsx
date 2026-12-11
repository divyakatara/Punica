import React from 'react';
import { api } from '../api/client.js';
import ConflictList from '../components/ConflictList.jsx';
import PageHeader from '../components/layout/PageHeader.jsx';
import StreakPomegranate from '../components/StreakPomegranate.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import { DisclaimerNote, ErrorState, Skeleton } from '../components/ui/Feedback.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { affirmationFor } from '../data/affirmations.js';
import { useAsync } from '../hooks/useAsync.js';
import { formatDay, toISODate } from '../utils/dates.js';
import { CONFIDENCE, sentenceCase } from '../utils/insights.js';
import { stepsForSlot } from '../utils/routine.js';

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
    <Card label="Streak" accent>
      <div className="streak">
        <StreakPomegranate days={streak.current} />
        <div>
          <p className="stat">{streak.current}</p>
          <p className="muted">{streak.current === 1 ? 'day' : 'days'} · best {streak.longest}</p>
        </div>
      </div>
      <p className="muted">{message}</p>
      <p className="muted" title="One freeze for every 7-day streak, up to 2. Used automatically on a missed day.">
        ❄️ {streak.freezes} streak {streak.freezes === 1 ? 'freeze' : 'freezes'}
      </p>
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
    <Card label="Today's routine">
      <div className="stack">
        {empty && <p className="muted">Add products to your shelf to build a routine.</p>}
        {!empty && slots.map((s) => (
          <div key={s.key}>
            <div className="row row--between"><strong>{s.label}</strong><span className="muted">{s.done}/{s.total}</span></div>
            <div className="progress" role="progressbar" aria-label={`${s.label} routine`} aria-valuemin={0}
              aria-valuemax={s.total} aria-valuenow={s.done}>
              <span style={{ width: `${s.total ? (s.done / s.total) * 100 : 0}%` }} />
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
    <Card label="Your patterns" title={title}>
      <div className="stack">
        <p className="muted">{text}</p>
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
    <>
      <PageHeader eyebrow={formatDay(today)} title={`${greeting()}, ${user.name || 'lovely'}.`} />
      {error && <ErrorState error={error} onRetry={reload} />}
      {!data && !error && <Skeleton lines={6} />}
      {data && (
        <div className="grid grid--2 grid--3">
          <StreakCard streak={data.streak} />

          <Card label="Daily check-in" title={data.log?.checked_in_at ? 'Checked in ✓' : 'How is your skin?'}>
            <div className="stack">
              <p className="muted">
                {data.log?.checked_in_at ? 'Noted for today. You can still add to it.' : 'Under a minute, and it feeds your patterns.'}
              </p>
              <Button variant={data.log?.checked_in_at ? 'secondary' : 'primary'} to="/check-in">
                {data.log?.checked_in_at ? 'Edit check-in' : 'Check in now'}
              </Button>
            </div>
          </Card>

          <RoutineCard shelf={data.shelf} routine={data.routine} />

          {data.routine.conflicts.length > 0 && (
            <Card label="Gentle heads-up">
              <ConflictList conflicts={data.routine.conflicts} />
            </Card>
          )}

          <Card label="Today's seed of thought">
            <p className="quote">{affirmationFor(today)}</p>
          </Card>

          <Card label="Skin weather" title="Coming soon">
            <p className="muted">UV, humidity and air quality, with a tip or two.</p>
          </Card>

          <PatternsCard insights={data.insights} />
        </div>
      )}
    </>
  );
}
