# Ward — web frontend

Next.js 16 (App Router) · React 19 · TypeScript · Tailwind CSS 4 · Recharts.

All `/api/*` requests are rewritten to the FastAPI service (`WARD_API_INTERNAL_URL`, default
`http://localhost:8010`), so the browser talks to one origin and the httpOnly session cookie
just works. `src/proxy.ts` sends signed-out visitors to `/login`; server layouts check the
session and role before rendering.

```bash
npm install
npm run dev        # http://localhost:3000 (expects the API on :8010)
npm run lint
npm run build
npm run test:e2e   # Playwright against a running stack (see ../README.md)
```

| Area | Files |
|---|---|
| Patient dashboard (replay clock, glucose chart, meal/photo/voice logging, result) | `src/components/dashboard/*` |
| "How Ward decided" (perception, attention, memory, knowledge tabs) | `src/components/result/*` |
| Clinician escalations, PDF, audit trail | `src/components/clinician/*` |
| API client and types | `src/lib/api.ts`, `src/lib/types.ts` |
