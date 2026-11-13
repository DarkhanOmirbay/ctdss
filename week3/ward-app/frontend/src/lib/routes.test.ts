import { describe, expect, it } from "vitest";

import { homeFor } from "./routes";

describe("homeFor", () => {
  it("sends each role to its own start page", () => {
    expect(homeFor("patient")).toBe("/dashboard");
    expect(homeFor("clinician")).toBe("/clinician");
  });
});
