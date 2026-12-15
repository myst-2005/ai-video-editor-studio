// Storage for quizzes and teacher accounts. Uses Postgres when DATABASE_URL is set (for hosting),
// otherwise JSON files in the data folder. The server keeps everything in memory and writes every change through.
import fs from "node:fs";
import path from "node:path";

export async function createStore({ dataFile, databaseUrl, Pool }) {
  if (databaseUrl) {
    if (!Pool) ({ Pool } = (await import("pg")).default);
    const ssl = /localhost|127\.0\.0\.1/.test(databaseUrl) ? false : { rejectUnauthorized: false };
    const pool = new Pool({ connectionString: databaseUrl, ssl, max: 5 });
    await pool.query(`CREATE TABLE IF NOT EXISTS quizzes (
      id TEXT PRIMARY KEY,
      title TEXT NOT NULL,
      data JSONB NOT NULL,
      updated_at BIGINT NOT NULL
    )`);
    await pool.query(`CREATE TABLE IF NOT EXISTS users (
      id TEXT PRIMARY KEY,
      email TEXT NOT NULL UNIQUE,
      data JSONB NOT NULL,
      created_at BIGINT NOT NULL
    )`);
    await pool.query(`CREATE TABLE IF NOT EXISTS ai_weekly_usage (
      user_id TEXT NOT NULL,
      week_start BIGINT NOT NULL,
      used INTEGER NOT NULL CHECK (used >= 0),
      PRIMARY KEY (user_id, week_start)
    )`);
    const parse = (rows) => rows.map((r) => (typeof r.data === "string" ? JSON.parse(r.data) : r.data));
    return {
      kind: "postgres",
      async aiUsed(userId, week) {
        const { rows } = await pool.query("SELECT used FROM ai_weekly_usage WHERE user_id = $1 AND week_start = $2", [userId, week]);
        return rows[0]?.used ?? 0;
      },
      async reserveAi(userId, week, count, limit) {
        await pool.query(
          "INSERT INTO ai_weekly_usage (user_id, week_start, used) VALUES ($1, $2, 0) ON CONFLICT DO NOTHING",
          [userId, week],
        );
        const { rowCount } = await pool.query(
          "UPDATE ai_weekly_usage SET used = used + $3 WHERE user_id = $1 AND week_start = $2 AND used + $3 <= $4",
          [userId, week, count, limit],
        );
        return rowCount === 1;
      },
      async releaseAi(userId, week, count) {
        await pool.query("UPDATE ai_weekly_usage SET used = used - CAST($3 AS INTEGER) WHERE user_id = $1 AND week_start = $2 AND used >= CAST($3 AS INTEGER)", [userId, week, count]);
      },
      async load() { return parse((await pool.query("SELECT data FROM quizzes ORDER BY updated_at DESC")).rows); },
      async upsert(q) {
        await pool.query(
          `INSERT INTO quizzes (id, title, data, updated_at) VALUES ($1, $2, $3, $4)
           ON CONFLICT (id) DO UPDATE SET title = EXCLUDED.title, data = EXCLUDED.data, updated_at = EXCLUDED.updated_at`,
          [q.id, q.title, JSON.stringify(q), q.updatedAt || 0]
        );
      },
      async remove(id) { await pool.query("DELETE FROM quizzes WHERE id = $1", [id]); },
      async loadUsers() { return parse((await pool.query("SELECT data FROM users ORDER BY created_at")).rows); },
      async upsertUser(u) {
        await pool.query(
          `INSERT INTO users (id, email, data, created_at) VALUES ($1, $2, $3, $4)
           ON CONFLICT (id) DO UPDATE SET email = EXCLUDED.email, data = EXCLUDED.data`,
          [u.id, u.email, JSON.stringify(u), u.createdAt || 0]
        );
      },
    };
  }

  const usersFile = path.join(path.dirname(dataFile), "users.json");
  const usageFile = path.join(path.dirname(dataFile), "ai-weekly-usage.json");
  const read = (f) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return []; } };
  const write = (f, list) => {
    fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f + ".tmp", JSON.stringify(list, null, 2));
    fs.renameSync(f + ".tmp", f); // never leave a half-written file
  };
  return {
    kind: "file",
    async aiUsed(userId, week) {
      return read(usageFile).find((row) => row.userId === userId && row.week === week)?.used ?? 0;
    },
    async reserveAi(userId, week, count, limit) {
      const rows = read(usageFile);
      let row = rows.find((entry) => entry.userId === userId && entry.week === week);
      if (!row) { row = { userId, week, used: 0 }; rows.push(row); }
      if (row.used + count > limit) return false;
      row.used += count;
      write(usageFile, rows);
      return true;
    },
    async releaseAi(userId, week, count) {
      const rows = read(usageFile);
      const row = rows.find((entry) => entry.userId === userId && entry.week === week);
      if (!row) return;
      row.used = Math.max(0, row.used - count);
      write(usageFile, rows);
    },
    async load() { return read(dataFile); },
    async upsert(q) { const list = read(dataFile).filter((x) => x.id !== q.id); list.unshift(q); write(dataFile, list); },
    async remove(id) { write(dataFile, read(dataFile).filter((x) => x.id !== id)); },
    async loadUsers() { return read(usersFile); },
    async upsertUser(u) { const list = read(usersFile).filter((x) => x.id !== u.id); list.push(u); write(usersFile, list); },
  };
}
