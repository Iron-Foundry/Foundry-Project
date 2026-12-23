import { expect, test } from "@playwright/test";

const API_URL = process.env.E2E_API_URL ?? "http://localhost:8000";

test("killcounts page reads its boards and models", async ({ page }) => {
  // `networkidle` can fire while the page still starts, so the journey waits for each answer.
  const answerTo = (path: string): Promise<number> =>
    page
      .waitForResponse((res) => res.url() === `${API_URL}${path}` && res.request().method() === "GET", { timeout: 20_000 })
      .then((res) => res.status());
  const [boards, models] = await Promise.all([
    answerTo("/clan/leaderboards/killcounts"),
    answerTo("/reference/leaderboard-models"),
    page.goto("/leaderboards/kc"),
  ]);

  expect(boards).toBe(200);
  // The models come from OSRSClans, so an outage there answers 502 or 503 and the page still works.
  expect([200, 502, 503]).toContain(models);
  await expect(page.getByRole("heading", { name: "Leaderboards" })).toBeVisible();
  // The seeded database holds no kills.
  await expect(page.getByText("No records yet.").or(page.getByRole("textbox", { name: "Search" }))).toBeVisible();
});
