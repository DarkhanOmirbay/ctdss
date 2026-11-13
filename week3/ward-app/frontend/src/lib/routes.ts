import type { Role } from "./types";

/** Where each role lands after signing in, and when it opens a page meant for the other role. */
export const homeFor = (role: Role): string => (role === "clinician" ? "/clinician" : "/dashboard");
