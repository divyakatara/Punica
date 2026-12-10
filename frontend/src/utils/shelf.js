import { PATCH_TEST_DAYS } from '../data/options.js';
import { dayNumber, toISODate } from './dates.js';

const FADE_WITHIN_DAYS = 45;

/** Days until the opened product passes its period-after-opening, or null if unknown. */
export function daysLeft(entry, today = toISODate()) {
  return entry.expires_on ? dayNumber(entry.expires_on) - dayNumber(today) : null;
}

/** 1 = fresh, fading to 0.45 as expiry approaches. */
export function freshness(entry, today) {
  const left = daysLeft(entry, today);
  if (left === null || left >= FADE_WITHIN_DAYS) return 1;
  return Math.max(0.45, 0.45 + (0.55 * Math.max(left, 0)) / FADE_WITHIN_DAYS);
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
