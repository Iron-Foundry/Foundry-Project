import { expect, test } from "@playwright/test";

const API_URL = process.env.E2E_API_URL ?? "http://localhost:8000";
const MODEL = "https://osrsclans.cc/api/v1/osrs/npcs/8061/animations/7948.glb";

test("players page reads its cards and may load the models", async ({ page }) => {
  // `networkidle` can fire while the page still starts, so the journey waits for the answer.
  const [answer] = await Promise.all([
    page.waitForResponse((res) => res.url() === `${API_URL}/frenzy/active/players` && res.request().method() === "GET", { timeout: 20_000 }),
    page.goto("/activities/frenzy/players"),
  ]);
  expect([200, 404]).toContain(answer.status());
  const state = page.getByRole("heading", { name: "Players" }).or(page.getByText("No active event right now."));
  await expect(state).toBeVisible();

  // The browser checks the page's CSP before Playwright sees the request, so a missing
  // connect-src entry still fails with the answer stubbed.
  await page.route(MODEL, (route) => route.fulfill({ status: 200, body: "glb", headers: { "access-control-allow-origin": "*" } }));
  const allowed = await page.evaluate(async (url) => {
    const blob = URL.createObjectURL(new Blob(["glb"]));
    const reached = await Promise.all([url, blob].map((u) => fetch(u).then(() => true, () => false)));
    URL.revokeObjectURL(blob);
    return reached;
  }, MODEL);
  expect(allowed, `[OSRSClans model, blob image] fetch: ${allowed.join(", ")}`).toEqual([true, true]);
});
