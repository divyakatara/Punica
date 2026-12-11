import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { CONFIDENCE, LAG_LABELS, sentenceCase } from '../../utils/insights.js';
import Button from '../ui/Button.jsx';
import Card from '../ui/Card.jsx';
import EvidenceTimeline from './EvidenceTimeline.jsx';

function Companions({ finding }) {
  const { also, also_more: more, similar, factor_type: type } = finding;
  return (
    <>
      {also.length > 0 && (
        <p className="muted case__also">
          {type === 'product' ? 'Anything in it could be behind this: ' : "Always appears with, so can't be separated: "}
          {also.join(', ')}{more > 0 && ` and ${more} more`}.
        </p>
      )}
      {similar.length > 0 && <p className="muted case__also">Often overlaps with: {similar.join(', ')}.</p>}
    </>
  );
}

export default function CaseCard({ finding, onVerdict }) {
  const [busy, setBusy] = useState(false);
  const confidence = CONFIDENCE[finding.confidence];
  const helper = finding.kind === 'helper';
  const confirmed = finding.status === 'confirmed';
  const name = sentenceCase(finding.label);

  async function decide(verdict) {
    setBusy(true);
    await onVerdict(finding, verdict);
    setBusy(false);
  }

  return (
    <motion.div layout initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, scale: 0.96 }}>
      <Card as="article" className={`case ${confirmed ? 'case--confirmed' : ''}`}
        label={confirmed ? '📌 You confirmed this' : helper ? 'Possible helper' : 'Suspect'}
        action={<span className={confidence.tone}>{confidence.label}</span>} title={name}>
        <div className="stack">
          <p>{finding.sentence}</p>
          <p className="muted">
            {LAG_LABELS[finding.lag_days]} · {confidence.note}
            {!finding.is_current && ' Your newer logs no longer show it clearly.'}
          </p>
          <EvidenceTimeline days={finding.timeline} subject={finding.label} />
          <Companions finding={finding} />
          <div className="row">
            {confirmed ? (
              <Button variant="ghost" size="small" loading={busy} onClick={() => decide('suspect')}>Unpin</Button>
            ) : (
              <>
                <Button variant="secondary" size="small" disabled={busy} onClick={() => decide('confirmed')}>
                  {helper ? 'Yes, helps ✓' : "That's it ✓"}
                </Button>
                <Button variant="ghost" size="small" disabled={busy} onClick={() => decide('dismissed')}>Not it ✗</Button>
              </>
            )}
          </div>
        </div>
      </Card>
    </motion.div>
  );
}
