#!/usr/bin/env node
// Zeigt, welche Drittanbieter und Cookies eine Website lädt, bevor man irgendetwas anklickt.
import { pathToFileURL } from "node:url";
import { getDomain } from "tldts";

const WAIT_MS = 5000;
const KNOWN = {
  "google-analytics.com": "Google Analytics (Tracking)",
  "googletagmanager.com": "Google Tag Manager (Tracking)",
  "doubleclick.net": "Google (Werbung)",
  "googlesyndication.com": "Google (Werbung)",
  "googleapis.com": "Google (z. B. Schriften)",
  "gstatic.com": "Google (z. B. Schriften)",
  "youtube.com": "YouTube",
  "facebook.net": "Meta (Tracking)",
  "facebook.com": "Meta (Tracking)",
  "hotjar.com": "Hotjar (Tracking)",
  "clarity.ms": "Microsoft Clarity (Tracking)",
  "criteo.com": "Criteo (Werbung)",
  "tiktok.com": "TikTok (Tracking)",
};

const site = (host) => getDomain(host) ?? host;

export function normalize(input) {
  const url = new URL(input.includes("://") ? input : `https://${input}`);
  if (!["http:", "https:"].includes(url.protocol)) throw new Error("nur http und https sind erlaubt");
  return url.href;
}

export function analyse(pageUrl, requestUrls, cookies, now = Date.now()) {
  const own = site(new URL(pageUrl).hostname);
  const counts = new Map();
  for (const url of requestUrls.map((u) => new URL(u))) {
    if (!/^(https?|wss?):$/.test(url.protocol)) continue;
    const domain = site(url.hostname);
    if (domain !== own) counts.set(domain, (counts.get(domain) ?? 0) + 1);
  }
  return {
    thirdParties: [...counts]
      .map(([domain, requests]) => ({ domain, requests, purpose: KNOWN[domain] ?? "" }))
      .sort((a, b) => b.requests - a.requests || a.domain.localeCompare(b.domain)),
    cookies: cookies.map(({ name, domain, expires }) => ({
      name,
      domain: domain.replace(/^\./, ""),
      thirdParty: site(domain.replace(/^\./, "")) !== own,
      days: expires < 0 ? null : Math.round((expires - now / 1000) / 86400),
    })),
  };
}

async function visit(url) {
  const { chromium } = await import("playwright");
  const browser = await chromium.launch();
  try {
    const context = await browser.newContext({ locale: "de-DE" });
    const requests = [];
    context.on("request", (request) => requests.push(request.url()));
    const page = await context.newPage();
    page.on("websocket", (socket) => requests.push(socket.url()));
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 30_000 });
    await page.waitForTimeout(WAIT_MS); // Tracker laden oft verzögert
    return analyse(page.url(), requests, await context.cookies());
  } finally {
    await browser.close();
  }
}

async function main([input]) {
  if (!input) {
    console.log("Benutzung: node scanner.mjs example.com");
    return 2;
  }
  try {
    const url = normalize(input);
    const { thirdParties, cookies } = await visit(url);
    console.log(`Geprüft: ${url} (ohne Klick auf einen Cookie-Banner)\n`);
    console.log(`Drittanbieter: ${thirdParties.length}`);
    for (const t of thirdParties) console.log(`  ${String(t.requests).padStart(4)}x  ${t.domain.padEnd(30)} ${t.purpose}`);
    console.log(`\nCookies: ${cookies.length}`);
    for (const c of cookies) {
      const life = c.days === null ? "bis Browser zu" : `${c.days} Tage`;
      console.log(`  ${c.name.padEnd(30)} ${c.domain.padEnd(26)} ${life}${c.thirdParty ? "  (Drittanbieter)" : ""}`);
    }
    return 0;
  } catch (error) {
    console.log(`Nicht prüfbar: ${error.message.split("\n")[0]}`);
    return 2;
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.exitCode = await main(process.argv.slice(2));
}
