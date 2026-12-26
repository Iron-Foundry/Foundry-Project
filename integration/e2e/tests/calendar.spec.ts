import { expect, test } from "@playwright/test";

const API_URL = process.env.E2E_API_URL ?? "http://localhost:8000";
const METRICS_API_KEY = process.env.E2E_METRICS_API_KEY ?? "e2e-metrics-key";
const HOUR = 3_600_000;

const inHours = (hours: number): string => new Date(Date.now() + hours * HOUR).toISOString();

test("a reported Discord event opens for a visitor", async ({ page, request }) => {
  const event = {
    id: "940000000000000001",
    name: "Nex mass",
    description: "Bring a **spec weapon**.",
    starts_at: inHours(24),
    ends_at: inHours(26),
    location: null,
    channel_id: "940000000000000050",
    channel_name: "Raids voice",
    host_name: "Oakheart",
    interested: 2,
    interested_names: ["Oakheart", "Marrow"],
    image_url: null,
    url: "https://discord.com/events/1/940000000000000001",
  };
  const report = await request.post(`${API_URL}/calendar/discord/events`, { headers: { "verification-code": METRICS_API_KEY }, data: { events: [event] } });
  expect(report.status(), await report.text()).toBe(204);

  await page.goto("/calendar");
  await page.getByRole("button", { name: "Nex mass, Discord event" }).click();

  const window = page.getByRole("dialog", { name: "Nex mass" });
  await expect(window.locator("strong")).toHaveText("spec weapon");
  await expect(window.getByText("Raids voice")).toBeVisible();
  await expect(window.getByText("Oakheart, Marrow")).toBeVisible();
  await expect(window.getByRole("link", { name: "Open in Discord" })).toHaveAttribute("href", event.url);
  await expect(window.getByRole("button", { name: /^(Edit|Cancel) event$|banner$/ })).toHaveCount(0);

  await page.keyboard.press("Escape");
  await expect(window).toBeHidden();
  await expect(page.getByRole("button", { name: "Create event" })).toHaveCount(0);
});
