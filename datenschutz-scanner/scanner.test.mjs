import assert from "node:assert/strict";
import { test } from "node:test";
import { analyse, normalize } from "./scanner.mjs";

const cookie = (name, domain, expires = -1) => ({ name, domain, expires, value: "geheim" });

test("eigene Subdomains sind keine Drittanbieter", () => {
  const { thirdParties } = analyse("https://www.shop.co.uk/", ["https://cdn.shop.co.uk/a.js", "https://shop.co.uk/"], []);
  assert.deepEqual(thirdParties, []);
});

test("fremde Domains mit gleicher Länder-Endung sind Drittanbieter", () => {
  const { thirdParties } = analyse("https://shop.co.uk/", ["https://tracker.co.uk/x"], []);
  assert.equal(thirdParties[0].domain, "tracker.co.uk");
});

test("Anfragen werden pro Anbieter gezählt und bekannte benannt", () => {
  const { thirdParties } = analyse("https://a.de/", [
    "https://fonts.googleapis.com/css", "https://b.de/1", "https://x.b.de/2", "data:text/plain,hi", "blob:https://c.de/1",
  ], []);
  assert.deepEqual(thirdParties, [
    { domain: "b.de", requests: 2, purpose: "" },
    { domain: "googleapis.com", requests: 1, purpose: "Google (z. B. Schriften)" },
  ]);
});

test("Cookies zeigen Herkunft und Laufzeit, nie den Wert", () => {
  const now = Date.UTC(2030, 0, 1);
  const { cookies } = analyse("https://a.de/", [], [cookie("sid", "a.de"), cookie("ad", ".b.de", now / 1000 + 86400 * 30)], now);
  assert.deepEqual(cookies, [
    { name: "sid", domain: "a.de", thirdParty: false, days: null },
    { name: "ad", domain: "b.de", thirdParty: true, days: 30 },
  ]);
});

test("localhost und IP-Adressen funktionieren", () => {
  assert.equal(analyse("http://127.0.0.1:8000/", ["http://127.0.0.1:8000/a", "http://127.0.0.2/a"], []).thirdParties.length, 1);
});

test("nur http und https sind erlaubt", () => {
  assert.equal(normalize("example.com"), "https://example.com/");
  assert.throws(() => normalize("file:///etc/passwd"));
});
