import type { Migration } from "../migration-runner.js";

/**
 * Who spent the Fyers quota, kept beside `fyers_daily_request_ledger` rather than inside it.
 *
 * The ledger is keyed by (day, endpoint) and read as exact endpoint names (the UI quote budget reads `quotes:api`) and as
 * a day total (the EOD reserve guard), so changing its key or its names would change what those readers see. This table
 * only adds the missing question -- which job or process sent the requests -- and nothing reads it for a decision.
 */
export const fyersRequestLedgerByCallerMigration: Migration = {
  id: "144-fyers-request-ledger-by-caller",
  sql: `
    CREATE TABLE IF NOT EXISTS fyers_request_ledger_by_caller (
      date_key TEXT NOT NULL,
      caller TEXT NOT NULL,
      endpoint TEXT NOT NULL,
      request_count INTEGER NOT NULL DEFAULT 0,
      updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (date_key, caller, endpoint)
    );
  `,
};
