"use client";

import { LogIn, Stethoscope, User } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { useState, type FormEvent } from "react";

import { Alert, Button } from "@/components/ui";
import { ApiError, api } from "@/lib/api";
import { homeFor } from "@/lib/routes";

const DEMO = {
  patient: process.env.NEXT_PUBLIC_DEMO_PATIENT_PASSWORD ?? "",
  clinician: process.env.NEXT_PUBLIC_DEMO_CLINICIAN_PASSWORD ?? "",
};

/** Only same-site relative paths are accepted as a post-login destination (no open redirects). */
function safeNext(next: string | null): string | null {
  return next && next.startsWith("/") && !next.startsWith("//") && !next.startsWith("/login") ? next : null;
}

export function LoginForm() {
  const router = useRouter();
  const next = safeNext(useSearchParams().get("next"));
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const user = await api.login(username, password);
      router.replace(next ?? homeFor(user.role));
      router.refresh();
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Sign-in failed. Please try again.");
      setBusy(false);
    }
  }

  const fillDemo = (who: "patient" | "clinician") => {
    setUsername(who);
    setPassword(DEMO[who]);
    setError(null);
  };

  return (
    <form onSubmit={submit} className="w-full max-w-sm space-y-5" noValidate>
      <div>
        <h1 className="text-2xl font-semibold text-slate-900">Sign in to Ward</h1>
        <p className="mt-1 text-sm text-slate-500">Use one of the demo accounts below.</p>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <button type="button" onClick={() => fillDemo("patient")}
          className="rounded-xl border border-slate-200 bg-white p-3 text-left text-sm hover:border-navy-500 hover:bg-navy-50">
          <User className="mb-1 size-4 text-module-perception" aria-hidden />
          <span className="block font-medium">Patient</span>
          <span className="text-xs text-slate-500">P036 · type 2 diabetes</span>
        </button>
        <button type="button" onClick={() => fillDemo("clinician")}
          className="rounded-xl border border-slate-200 bg-white p-3 text-left text-sm hover:border-navy-500 hover:bg-navy-50">
          <Stethoscope className="mb-1 size-4 text-module-review" aria-hidden />
          <span className="block font-medium">Clinician</span>
          <span className="text-xs text-slate-500">reviews escalations</span>
        </button>
      </div>

      <div className="space-y-3">
        <label className="block text-sm font-medium text-slate-700">
          Username
          <input value={username} onChange={(e) => setUsername(e.target.value)} autoComplete="username" required maxLength={64}
            className="mt-1 block w-full rounded-xl border border-slate-300 px-3 py-2 text-slate-900 shadow-sm focus:border-navy-500 focus:outline-none" />
        </label>
        <label className="block text-sm font-medium text-slate-700">
          Password
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} autoComplete="current-password" required maxLength={128}
            className="mt-1 block w-full rounded-xl border border-slate-300 px-3 py-2 text-slate-900 shadow-sm focus:border-navy-500 focus:outline-none" />
        </label>
      </div>

      {error && <Alert tone="error">{error}</Alert>}

      <Button type="submit" size="lg" className="w-full" loading={busy} icon={<LogIn className="size-4" aria-hidden />}
        disabled={!username || !password}>
        Sign in
      </Button>
    </form>
  );
}
