import { expect, test } from "@playwright/test";

const IMAGE_TAG = /<meta property="og:image" content="([^"]+)">/;

for (const path of ["/", "/rules", "/about", "/leaderboards/clog", "/leaderboards/ranking", "/competitions", "/resources/no-such-guide"]) {
  test(`${path} links to a moving card`, async ({ request }) => {
    const html = await (await request.get(path)).text();
    const address = IMAGE_TAG.exec(html)?.[1];
    expect(address, "the page names no card").toBeDefined();

    const card = await request.get(new URL(address!).pathname);
    expect(card.status()).toBe(200);
    expect(card.headers()["content-type"]).toBe("image/gif");
    const image = await card.body();
    expect(image.subarray(0, 6).toString()).toBe("GIF89a");
    expect([image.readUInt16LE(6), image.readUInt16LE(8)]).toEqual([800, 420]);
  });
}

test("an unknown player still gets a card", async ({ request }) => {
  const card = await request.get("/embed/member/no-such-player.gif");
  expect(card.status()).toBe(200);
  expect(card.headers()["content-type"]).toBe("image/gif");
});
