// Server-side session lookup for layouts and pages (runs on the Next.js server only).
import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import { homeFor } from "./routes";
import type { Role, User } from "./types";

const API = process.env.WARD_API_INTERNAL_URL ?? "http://localhost:8010";
const SESSION_COOKIE = "ward_session";
const JWT_SHAPE = /^[\w-]+\.[\w-]+\.[\w-]+$/;

export async function getSessionUser(): Promise<User | null> {
  const token = (await cookies()).get(SESSION_COOKIE)?.value;
  if (!token || !JWT_SHAPE.test(token)) return null;
  try {
    const res = await fetch(`${API}/api/auth/me`, { headers: { cookie: `${SESSION_COOKIE}=${token}` }, cache: "no-store" });
    return res.ok ? ((await res.json()) as User) : null;
  } catch {
    return null;
  }
}

/** Use at the top of a page: signed-out users go to /login, wrong roles go to their own home page. */
export async function requireRole(role: Role): Promise<User> {
  const user = await getSessionUser();
  if (!user) redirect("/login");
  if (user.role !== role) redirect(homeFor(user.role));
  return user;
}
