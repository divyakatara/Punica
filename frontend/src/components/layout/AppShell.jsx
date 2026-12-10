import React from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import { motion, useReducedMotion } from 'framer-motion';
import AppNavbar from './AppNavbar.jsx';
import BottomNav from './BottomNav.jsx';

/** Frame for signed-in pages, with a soft page transition. */
export default function AppShell() {
  const { pathname } = useLocation();
  const reduceMotion = useReducedMotion();
  return (
    <div className="app-page">
      <AppNavbar />
      <motion.main
        key={pathname}
        className="app-main"
        initial={reduceMotion ? false : { opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25 }}
      >
        <Outlet />
      </motion.main>
      <BottomNav />
    </div>
  );
}
