/**
 * A job that is deliberately started some seconds after its cron tick (the two ICT bots read the bar 30 s after the 5-minute boundary,
 * because at the boundary itself the bar that has just closed is not yet saved as complete).
 *
 * The delayed start is a `setTimeout` created by the tick. A timer outlives the conditions it was created under: when the host sleeps, the
 * timer fires when it wakes -- on 2026-11-27 the timer made at the 14:05 tick ran the ICT bots at 17:19, after the close. Two things follow
 * and both are fixed here:
 *
 * 1. The run belongs to the TICK that created it, not to the moment the timer happens to fire. The claim is keyed by the tick's due minute, so
 *    two scheduler processes whose timers fire either side of a minute boundary still contend for the same claim instead of both running.
 * 2. The run is only valid inside its tick's window. A timer that fires after the window (the next tick has its own delayed run, and the
 *    bar the bots read has moved on) is skipped and logged, never run late.
 */
export const DELAYED_RUN_WINDOW_MS = 4 * 60_000;

export interface DelayedRunWindow {
  /** The due minute of the cron tick that created the timer: the claim key for the run. */
  readonly dueMinute: Date;
  /** The run is skipped if the timer fires at or after this instant. */
  readonly expiresAt: Date;
}

export function delayedRunWindow(tickDueMinute: Date, windowMs: number = DELAYED_RUN_WINDOW_MS): DelayedRunWindow {
  return { dueMinute: tickDueMinute, expiresAt: new Date(tickDueMinute.getTime() + windowMs) };
}

/** How many whole seconds past its window a timer fired, or null when it fired inside the window. */
export function delayedRunLateBySeconds(window: DelayedRunWindow, now: Date): number | null {
  const lateMs = now.getTime() - window.expiresAt.getTime();
  return lateMs >= 0 ? Math.floor(lateMs / 1000) : null;
}
