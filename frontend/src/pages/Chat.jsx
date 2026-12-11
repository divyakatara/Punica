import React, { useEffect, useRef, useState } from 'react';
import { api, tokenStore } from '../api/client.js';
import Message from '../components/chat/Message.jsx';
import PageHeader from '../components/layout/PageHeader.jsx';
import Button from '../components/ui/Button.jsx';
import { DisclaimerNote } from '../components/ui/Feedback.jsx';
import '../styles/chat.css';

const SUGGESTIONS = ['Why did I break out this week?', 'Is my routine too harsh?', 'What should I patch-test first?'];

// Kept in memory only: it survives moving between pages, and is gone on reload or log out.
const session = { token: null, messages: [] };

function loadSession() {
  const token = tokenStore.get();
  if (session.token !== token) Object.assign(session, { token, messages: [] });
  return session.messages;
}

export default function Chat() {
  const [messages, setMessages] = useState(loadSession);
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [demo, setDemo] = useState(false);
  const endRef = useRef(null);

  useEffect(() => {
    session.messages = messages;
    if (messages.length) endRef.current?.scrollIntoView({ block: 'nearest' });
  }, [messages, busy]);

  async function send(text) {
    const message = text.trim();
    if (!message || busy) return;
    const history = messages.filter((m) => m.content).map(({ role, content }) => ({ role, content: content.slice(0, 4000) }));
    const withQuestion = [...messages, { role: 'user', content: message }];
    setMessages(withQuestion);
    setDraft('');
    setError('');
    setBusy(true);
    try {
      const { reply, safety, is_demo: isDemo } = await api.post('/chat', { message, history: history.slice(-10) });
      setDemo(isDemo);
      setMessages([...withQuestion, { role: 'assistant', content: reply, safety }]);
    } catch (e) {
      setMessages(messages); // give the question back to retry
      setDraft(message);
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <PageHeader eyebrow="Ask Punica" title="Talk it through">
        Answers draw on your shelf, your last month of logs and your patterns.
      </PageHeader>

      <div className="chat">
        {demo && <p className="badge badge--gold">Demo mode: no AI key is set up</p>}
        <ol className="chat__log" aria-live="polite">
          {messages.length === 0 && (
            <li className="chat__welcome">
              <span aria-hidden="true">🌸</span>
              <p>What's on your mind?</p>
              <div className="chat__suggestions">
                {SUGGESTIONS.map((s) => (
                  <button key={s} type="button" className="chip" onClick={() => send(s)}>{s}</button>
                ))}
              </div>
            </li>
          )}
          {messages.map((m, i) => <Message key={i} message={m} />)}
          {busy && <li className="bubble bubble--assistant bubble--typing" role="status">Punica is thinking…</li>}
        </ol>
        <span ref={endRef} />

        {error && <p className="field__error" role="alert">{error}</p>}
        <form className="chat__form" onSubmit={(e) => { e.preventDefault(); send(draft); }}>
          <textarea className="text-input" rows={2} maxLength={1000} aria-label="Your question"
            placeholder="Ask about your skin…" value={draft} onChange={(e) => setDraft(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(draft); }
            }} />
          <Button type="submit" disabled={!draft.trim() || busy}>Send</Button>
        </form>
        {messages.length > 0 && (
          <Button variant="ghost" size="small" disabled={busy} onClick={() => setMessages([])}>Clear conversation</Button>
        )}
        <DisclaimerNote />
        <p className="muted chat__privacy">Punica doesn't save this conversation.</p>
      </div>
    </>
  );
}
