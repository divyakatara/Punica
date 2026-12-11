import React from 'react';
import { motion } from 'framer-motion';

export function SafetyBanner({ safety }) {
  return (
    <p className={`safety safety--${safety.level}`} role="alert">
      <strong>{safety.level === 'urgent' ? 'Please get urgent care' : 'Worth getting this looked at'}</strong>
      {safety.message}
    </p>
  );
}

export default function Message({ message }) {
  return (
    <motion.li className={`bubble bubble--${message.role}`} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }}>
      <span className="sr-only">{message.role === 'user' ? 'You said:' : 'Punica said:'}</span>
      {message.safety && <SafetyBanner safety={message.safety} />}
      {message.content && <p>{message.content}</p>}
    </motion.li>
  );
}
