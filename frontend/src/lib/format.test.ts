import { describe, expect, it } from "vitest";

import { addMinutes, decisionMeta, formatDuration, humanize, signed, toInputValue } from "./format";

describe("format helpers", () => {
  it("adds minutes across midnight without introducing a time zone", () => {
    expect(addMinutes("2022-04-07T23:55:00", 10)).toBe("2022-04-08T00:05:00");
  });

  it("formats signed glucose changes with a real minus sign", () => {
    expect(signed(119)).toBe("+119");
    expect(signed(-14.2)).toBe("−14");
    expect(signed(null)).toBe("—");
  });

  it("maps decisions to labels and tones", () => {
    expect(decisionMeta("coaching")).toEqual({ label: "Coaching", tone: "green" });
    expect(decisionMeta("safety_alert_and_professional_review").tone).toBe("red");
  });

  it("formats memory expiry", () => {
    expect(formatDuration(3 * 3600 - 60)).toBe("2 h 59 min");
    expect(formatDuration(0)).toBe("expired");
  });

  it("prepares values for datetime-local inputs", () => {
    expect(toInputValue("2022-04-03T13:45:00")).toBe("2022-04-03T13:45");
    expect(humanize("barrier:walking")).toBe("barrier walking");
  });
});
