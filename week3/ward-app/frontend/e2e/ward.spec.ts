import { expect, test, type Page } from "@playwright/test";

const PATIENT_PASSWORD = process.env.WARD_DEMO_PATIENT_PASSWORD ?? "ward-patient-demo";
const CLINICIAN_PASSWORD = process.env.WARD_DEMO_CLINICIAN_PASSWORD ?? "ward-clinician-demo";
const ANALYSIS_TIMEOUT = 180_000; // the first analysis may wait for the photo/voice models

async function signIn(page: Page, username: string, password: string) {
  await page.goto("/login");
  await page.getByLabel("Username").fill(username);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
}

async function analyse(page: Page, scenario: string) {
  await page.getByRole("button", { name: new RegExp(`^${scenario}\\b`) }).click();
  await page.getByRole("button", { name: /Analyse with Ward/ }).click();
  await expect(page.getByRole("button", { name: /Analyse with Ward/ })).toBeEnabled({ timeout: ANALYSIS_TIMEOUT });
  return page.getByTestId("ward-message");
}

test.describe.serial("Ward web app", () => {
  test("the landing page explains the project and leads to the demo", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toContainText("perceives, attends, remembers and explains");
    await expect(page.getByRole("link", { name: /nateraw\/food/ })).toHaveAttribute("href", "https://huggingface.co/nateraw/food");
    await expect(page.getByRole("link", { name: /openai\/whisper-tiny\.en/ })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Implementation of a cognitive prototype of an AI system" })).toBeVisible();
    await expect(page.getByText("Compare a high and a low example")).toBeVisible();
    await page.getByRole("link", { name: "Try the live demo" }).first().click();
    await expect(page).toHaveURL(/\/login$/);
    await page.getByRole("link", { name: "About Ward" }).click();
    await expect(page).toHaveURL(/\/$/);
  });

  test("signed-out visitors are sent to the login page", async ({ page }) => {
    await page.goto("/dashboard");
    await expect(page).toHaveURL(/\/login\?next=%2Fdashboard/);
  });

  test("a wrong password is rejected", async ({ page }) => {
    await signIn(page, "patient", "definitely-wrong");
    // Next.js also renders an empty role="alert" route announcer, so match ours by its text
    await expect(page.getByRole("alert").filter({ hasText: "Wrong username or password" })).toBeVisible();
  });

  test("patient: stored feedback changes the next advice", async ({ page }) => {
    await signIn(page, "patient", PATIENT_PASSWORD);
    await expect(page).toHaveURL(/\/dashboard/);

    // start from an empty memory so the run is reproducible
    await page.goto("/memory");
    await page.getByRole("button", { name: "Forget everything" }).click();
    await page.getByRole("button", { name: "Yes, erase everything" }).click();
    await expect(page.getByText(/Ward has forgotten everything/)).toBeVisible();

    await page.goto("/dashboard");
    await expect(page.getByText("Glucose").first()).toBeVisible();

    const e1 = await analyse(page, "E1");
    await expect(e1).toContainText("walk");
    await page.getByRole("textbox", { name: "Comment" }).fill("I can't walk after lunch, I'm at work.");
    await page.getByRole("button", { name: "Dismiss" }).click();
    await expect(page.getByText(/Ward will remember/)).toBeVisible();

    const e2 = await analyse(page, "E2");
    await expect(e2).toContainText("did not rise");

    const e3 = await analyse(page, "E3");
    await expect(e3).toContainText("salad bowl");
    await page.getByRole("tab", { name: "Knowledge" }).click();
    await expect(page.getByText("Personal evidence", { exact: false }).first()).toBeVisible();
    await page.getByRole("tab", { name: "Memory" }).click();
    await expect(page.getByText(/barrier walking/i)).toBeVisible();

    // the memory page lists what was stored
    await page.goto("/memory");
    await expect(page.getByRole("cell", { name: /burrito/ }).first()).toBeVisible();
    await expect(page.getByText(/barrier walking: after lunch at work/i)).toBeVisible();
  });

  test("patient: a confirmed night-time low is escalated", async ({ page }) => {
    await signIn(page, "patient", PATIENT_PASSWORD);
    const e4 = await analyse(page, "E4");
    await expect(e4).toContainText("below 70 mg/dL");
    await expect(page.getByText("sent for professional review").first()).toBeVisible();
  });

  test("decision lab: WSM and TOPSIS rank Ward's actions (Assignment 4)", async ({ page }) => {
    await signIn(page, "patient", PATIENT_PASSWORD);
    await page.getByRole("link", { name: "Decision Lab" }).click();
    await expect(page.getByTestId("winner-wsm")).toHaveText("Alternative meal");
    await expect(page.getByTestId("winner-topsis")).toHaveText("Water alternative");
    await expect(page.getByTestId("same-winner")).toContainText("No");

    await page.getByLabel("Preset").selectOption("Relevance-focused");
    await expect(page.getByTestId("winner-wsm")).toHaveText("Post-meal walk");
    await expect(page.getByTestId("winner-topsis")).toHaveText("Post-meal walk");

    // invalid weights are reported, never ranked; normalising them is an explicit step
    await page.getByLabel("Practical effort", { exact: true }).fill("0.5");
    await expect(page.getByText("The inputs are not valid, so nothing was ranked.")).toBeVisible();
    await expect(page.getByTestId("winner-wsm")).toHaveCount(0);
    await page.getByRole("button", { name: "Normalize entered weights" }).click();
    await expect(page.getByTestId("winner-wsm")).toBeVisible();

    // the situation derived from Ward's latest analysis (E4, a safety alert) blocks the ranking
    const situation = page.getByLabel("Situation");
    await situation.selectOption({ label: (await situation.locator("option").first().textContent())! });
    await expect(situation.locator("option").first()).toContainText("From your latest analysis · E4");
    await expect(page.getByText(/Ranking blocked/)).toBeVisible();
  });

  test("clinician: reviews the escalation and downloads the PDF", async ({ page }) => {
    await signIn(page, "clinician", CLINICIAN_PASSWORD);
    await expect(page).toHaveURL(/\/clinician/);
    await page.getByRole("link", { name: /P036 · low glucose confirmed/ }).first().click();
    await expect(page.getByRole("heading", { name: /professional review/ })).toBeVisible();
    const pdf = page.getByRole("link", { name: "PDF summary" });
    const response = await page.request.get((await pdf.getAttribute("href"))!);
    expect(response.headers()["content-type"]).toBe("application/pdf");
    await page.getByRole("button", { name: "Mark reviewed" }).click();
    await expect(page.getByText("reviewed", { exact: true }).first()).toBeVisible();
    await page.getByRole("link", { name: "Audit trail" }).click();
    await expect(page.getByText("download pdf").first()).toBeVisible();
  });

  test("roles are enforced in the browser", async ({ page }) => {
    await signIn(page, "clinician", CLINICIAN_PASSWORD);
    await expect(page).toHaveURL(/\/clinician/);
    await page.goto("/dashboard");
    await expect(page).toHaveURL(/\/clinician$/);
    // signed in, the landing page leads back into the app
    await page.goto("/");
    await page.getByRole("link", { name: "Open escalations" }).first().click();
    await expect(page).toHaveURL(/\/clinician$/);
  });
});
