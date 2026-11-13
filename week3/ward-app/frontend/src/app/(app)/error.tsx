"use client";

import { Alert, Button } from "@/components/ui";

export default function AppError({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div className="mx-auto max-w-xl space-y-4 py-16">
      <Alert tone="error" title="This page could not be loaded">
        {error.message || "Unexpected error."}
      </Alert>
      <Button variant="secondary" onClick={reset}>Try again</Button>
    </div>
  );
}
