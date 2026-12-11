import React from 'react';
import { AnimatePresence } from 'framer-motion';
import { api } from '../api/client.js';
import SeedCount from '../components/brand/SeedCount.jsx';
import CaseCard from '../components/insights/CaseCard.jsx';
import ProgressRing from '../components/insights/ProgressRing.jsx';
import PageHeader from '../components/layout/PageHeader.jsx';
import Button from '../components/ui/Button.jsx';
import Card from '../components/ui/Card.jsx';
import { DisclaimerNote, EmptyState, ErrorState, Skeleton } from '../components/ui/Feedback.jsx';
import { useToast } from '../components/ui/Toast.jsx';
import { useAsync } from '../hooks/useAsync.js';
import '../styles/insights.css';

function NotReady({ data }) {
  return (
    <Card>
      <div className="empty-state">
        <ProgressRing value={data.logged_days} max={data.days_needed} />
        <SeedCount value={data.logged_days} total={data.days_needed} />
        <h2>Keep logging — Punica needs ~2 weeks to spot patterns</h2>
        <p>Check in daily and tick your routine. Patterns become more reliable after two or three months.</p>
        <Button to="/check-in">Check in today</Button>
      </div>
    </Card>
  );
}

export default function Insights() {
  const notify = useToast();
  // Recompute on every visit so today's logs are included.
  const { data, error, reload, setData } = useAsync(() => api.post('/insights/recompute'), []);

  async function onVerdict(finding, verdict) {
    try {
      const updated = await api.post(`/insights/triggers/${finding.id}/feedback`, { verdict });
      const apply = (list) => list.flatMap((f) => (f.id !== finding.id ? [f] : verdict === 'dismissed' ? [] : [updated]));
      setData({ ...data, triggers: apply(data.triggers), helpers: apply(data.helpers) });
      if (verdict === 'dismissed') notify("Dismissed. Punica won't show it again.");
      if (verdict === 'confirmed') notify('Pinned to the top 📌');
    } catch (e) {
      notify(e.message, 'error');
    }
  }

  const list = (findings) => (
    <div className="grid grid--2">
      <AnimatePresence>
        {findings.map((f) => <CaseCard key={f.id} finding={f} onVerdict={onVerdict} />)}
      </AnimatePresence>
    </div>
  );

  return (
    <>
      <PageHeader eyebrow="Your patterns" title="Case Files">
        What has tended to come before your flare days. These are patterns in your logs, not proof of cause.
      </PageHeader>
      <DisclaimerNote />

      {error && <ErrorState error={error} onRetry={reload} />}
      {!data && !error && <Skeleton lines={6} label="Looking through your logs" />}
      {data && !data.ready && <NotReady data={data} />}

      {data?.ready && (
        <>
          <p className="muted">
            <SeedCount value={data.logged_days} /> Based on {data.logged_days} logged days, {data.flare_days} of them flare days.
          </p>
          {data.triggers.length > 0 ? list(data.triggers) : (
            <Card>
              <EmptyState icon="🔍" title="No clear suspects yet">
                Nothing stands out from chance so far. That can be good news; keep logging and Punica keeps looking.
              </EmptyState>
            </Card>
          )}
          {data.helpers.length > 0 && (
            <>
              <h2>Helpers</h2>
              <p className="muted">Things your calmer days have had in common.</p>
              {list(data.helpers)}
            </>
          )}
        </>
      )}
    </>
  );
}
