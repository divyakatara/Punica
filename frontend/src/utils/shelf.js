import { PATCH_TEST_DAYS } from '../data/options.js';
import { dayNumber, toISODate } from './dates.js';

export const SOON_DAYS = 30;

/** Days until the opened product passes its period-after-opening, or null if unknown. */
export function daysLeft(entry, today = toISODate()) {
  return entry.expires_on ? dayNumber(entry.expires_on) - dayNumber(today) : null;
}

/** 1 = fresh, fading gently to 0.65 as expiry approaches. */
export function freshness(entry, today) {
  const left = daysLeft(entry, today);
  if (left === null || left >= SOON_DAYS) return 1;
  return 0.65 + (0.35 * Math.max(left, 0)) / SOON_DAYS;
}

/** How full the jar looks: 1 when just opened, nearly empty as its date arrives. */
export function liquidLevel(entry, today) {
  const left = daysLeft(entry, today);
  if (left === null || !entry.opened_on) return 0.7; // no date, so no countdown to show
  const span = dayNumber(entry.expires_on) - dayNumber(entry.opened_on);
  return Math.min(1, Math.max(0.08, left / span));
}

export function expiryLabel(entry, today) {
  const left = daysLeft(entry, today);
  if (left === null) return 'No expiry set';
  if (left < 0) return 'Past its date';
  if (left === 0) return 'Expires today';
  return left > 60 ? `${Math.round(left / 30)} months left` : `${left} days left`;
}

/** "Day 3 of 7" while a patch test runs, then a prompt to decide. */
export function patchTestLabel(entry, today = toISODate()) {
  if (!entry.is_patch_test || !entry.started_on) return null;
  const day = dayNumber(today) - dayNumber(entry.started_on) + 1;
  return day <= PATCH_TEST_DAYS ? `Patch test · day ${day} of ${PATCH_TEST_DAYS}` : 'Patch test complete — how did it go?';
}
