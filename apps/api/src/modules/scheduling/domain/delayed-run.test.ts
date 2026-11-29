import { describe, expect, it } from "vitest";
import { DELAYED_RUN_WINDOW_MS, delayedRunLateBySeconds, delayedRunWindow } from "./delayed-run.js";
import { toDueMinute } from "./scheduled-job.js";

describe("delayed run window", () => {
  const tick = toDueMinute(new Date("2026-11-27T08:35:00.250Z")); // the 14:05 IST tick of 2026-11-27

  it("is keyed by the tick's due minute and lasts four minutes", () => {
    const window = delayedRunWindow(tick);
    expect(window.dueMinute.toISOString()).toBe("2026-11-27T08:35:00.000Z");
    expect(window.expiresAt.getTime() - tick.getTime()).toBe(DELAYED_RUN_WINDOW_MS);
    expect(DELAYED_RUN_WINDOW_MS).toBe(240_000);
  });

  it("lets a timer that fires on time, or a little late, run", () => {
    const window = delayedRunWindow(tick);
    expect(delayedRunLateBySeconds(window, new Date("2026-11-27T08:35:30.000Z"))).toBeNull();   // the normal 30 s
    expect(delayedRunLateBySeconds(window, new Date("2026-11-27T08:36:45.000Z"))).toBeNull();   // an event-loop stall of ~75 s
    expect(delayedRunLateBySeconds(window, new Date("2026-11-27T08:38:59.999Z"))).toBeNull();   // last instant inside the window
  });

  it("skips a timer that fires after the window, as when the host slept and woke at 17:19 IST", () => {
    const window = delayedRunWindow(tick);
    expect(delayedRunLateBySeconds(window, new Date("2026-11-27T08:39:00.000Z"))).toBe(0);      // exactly at the end counts as expired
    const wake = new Date("2026-11-27T11:49:00.000Z");                                           // 17:19 IST
    expect(delayedRunLateBySeconds(window, wake)).toBe(Math.floor((wake.getTime() - window.expiresAt.getTime()) / 1000));
    expect(delayedRunLateBySeconds(window, wake)!).toBeGreaterThan(3 * 3600);
  });

  it("gives two processes whose timers fire either side of a minute the same claim minute", () => {
    // Fired 29 s and 31 s after the same tick would be 08:35 and 08:36 by the old "now" rule; the tick's minute is what is claimed.
    const a = delayedRunWindow(toDueMinute(new Date("2026-11-27T08:35:00.100Z")));
    const b = delayedRunWindow(toDueMinute(new Date("2026-11-27T08:35:00.900Z")));
    expect(a.dueMinute.getTime()).toBe(b.dueMinute.getTime());
  });
});
