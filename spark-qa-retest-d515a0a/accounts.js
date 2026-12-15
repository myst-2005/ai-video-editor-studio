// Teacher accounts: sign up with name + email + password, or with Google.
// Sessions are signed tokens (HMAC), so the server keeps no session table.
import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { promisify } from "node:util";

const scrypt = promisify(crypto.scrypt);

export class AuthError extends Error {
  constructor(status, message, extra = {}) { super(message); this.status = status; this.extra = extra; }
}

// Secret for signing session tokens. SESSION_SECRET wins; otherwise one is made once and kept in the data folder.
export function sessionSecret(dataDir) {
  if (process.env.SESSION_SECRET) return process.env.SESSION_SECRET;
  const file = path.join(dataDir, "session-secret");
  try { const s = fs.readFileSync(file, "utf8").trim(); if (s) return s; } catch { /* make one */ }
  const s = crypto.randomBytes(32).toString("hex");
  fs.mkdirSync(dataDir, { recursive: true });
  fs.writeFileSync(file, s, { mode: 0o600 });
  return s;
}

export function createSessions(secret, days = 30) {
  const sign = (s) => crypto.createHmac("sha256", secret).update(s).digest("base64url");
  return {
    issue(uid) {
      const body = Buffer.from(JSON.stringify({ uid, exp: Date.now() + days * 864e5 })).toString("base64url");
      return `${body}.${sign(body)}`;
    },
    verify(token) {
      if (typeof token !== "string" || token.length > 500) return null;
      const [body, sig] = token.split(".");
      if (!body || !sig) return null;
      const good = sign(body);
      if (sig.length !== good.length || !crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(good))) return null;
      try { const d = JSON.parse(Buffer.from(body, "base64url").toString()); return d.exp > Date.now() ? d.uid : null; } catch { return null; }
    },
  };
}

async function hashPassword(pw) {
  const salt = crypto.randomBytes(16);
  const hash = await scrypt(pw, salt, 64);
  return `scrypt$${salt.toString("base64url")}$${hash.toString("base64url")}`;
}
async function checkPassword(pw, stored) {
  const [kind, salt, hash] = String(stored || "").split("$");
  if (kind !== "scrypt" || !salt || !hash) return false;
  const got = await scrypt(pw, Buffer.from(salt, "base64url"), 64);
  const want = Buffer.from(hash, "base64url");
  return got.length === want.length && crypto.timingSafeEqual(got, want);
}

const cleanName = (n) => String(n || "").replace(/\s+/g, " ").trim().slice(0, 60);
const cleanEmail = (e) => String(e || "").trim().toLowerCase().slice(0, 200);
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
export const publicUser = (u) => ({ id: u.id, name: u.name, email: u.email, google: !!u.googleSub });

export async function createAccounts({ store }) {
  let users = await store.loadUsers();
  const byEmail = (email) => users.find((u) => u.email === email);

  async function add(user) {
    await store.upsertUser(user);
    users.push(user);
    return user;
  }

  return {
    count: () => users.length,
    byId: (id) => users.find((u) => u.id === id) || null,
    async signup({ name, email, password }) {
      name = cleanName(name); email = cleanEmail(email); password = String(password || "");
      if (!name) throw new AuthError(400, "Please enter your name.");
      if (!EMAIL_RE.test(email)) throw new AuthError(400, "Please enter a valid email address.");
      if (password.length < 8) throw new AuthError(400, "Use a password of at least 8 characters.");
      if (byEmail(email)) throw new AuthError(409, "There's already an account with this email. Sign in instead.");
      return add({ id: crypto.randomUUID(), name, email, passHash: await hashPassword(password), createdAt: Date.now() });
    },

    async login({ email, password }) {
      const u = byEmail(cleanEmail(email));
      if (u && !u.passHash) throw new AuthError(400, "This account signs in with Google. Use the Google button.");
      if (!u || !(await checkPassword(String(password || ""), u.passHash))) throw new AuthError(401, "Wrong email or password.", { badLogin: true });
      return u;
    },

    // payload: the verified Google ID token claims (sub, email, email_verified, name).
    async google(payload) {
      const sub = String(payload?.sub || "");
      const email = cleanEmail(payload?.email);
      if (!sub || !email || payload.email_verified === false) throw new AuthError(400, "Google didn't confirm this email address.");
      let u = users.find((x) => x.googleSub === sub);
      if (u) return { user: u, isNew: false };
      u = byEmail(email);
      if (u) { // same email signed up with a password before: link Google to it
        u.googleSub = sub;
        await store.upsertUser(u);
        return { user: u, isNew: false };
      }
      const user = await add({ id: crypto.randomUUID(), name: cleanName(payload.name) || email.split("@")[0], email, googleSub: sub, createdAt: Date.now() });
      return { user, isNew: true };
    },
  };
}
