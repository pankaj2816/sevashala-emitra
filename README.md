# eMitra Service Portal: white-label template

A ready website for an eMitra Kendra or cyber cafe. Customers pick a service, upload documents, check and sign the filled form, pay by UPI, track their request, chat with the owner, book a visit and see form last dates. The owner runs everything from a private dashboard that opens only for the shop's Google account plus a PIN. Hindi + English. All data stays in the shop's own Google Drive and Sheet, so hosting costs ₹0.

**Everything that changes from shop to shop is in one file: [`client.json`](client.json).** Edit it, run `python build.py`, publish.

Setting up a new shop: follow **[CLIENT-SETUP.md](CLIENT-SETUP.md)**.

## What goes in client.json

| Key | What it is |
|---|---|
| `shop.name`, `shop.sub` | Shop name and the small line under it (e.g. "eMitra Kendra") |
| `shop.logoLetter` | 1 or 2 letters shown in the logo box (use English letters) |
| `shop.address`, `shop.phone` | Shown in the footer and the Help page. Phone = 10-digit mobile / WhatsApp |
| `shop.upiId` | UPI ID for the pay button and QR, like `shopname@okaxis` |
| `shop.googleReviewLink` | Optional. Google "ask for reviews" link |
| `shop.hours`, `shop.visitBooking` | Opening time, closing time, open days (0 = Sunday … 6 = Saturday), visit booking on/off |
| `colors.primary`, `colors.accent`, `colors.background` | Brand colours. Every other shade, the app icons and the phone theme colour are made from these |
| `domain` | The shop's domain, like `myshop.in`. Written to `CNAME` for GitHub Pages |
| `google.account` | The shop's Google account (Gmail). Only this account can open the owner dashboard |
| `google.customerLink` | The Apps Script "Customers" web app URL (ends in `/exec`). Empty = the site is a preview |
| `google.signInClientId` | Google sign-in client ID for the website owner login (CLIENT-SETUP.md 3B). Empty = owner login on the website is off |
| `requestIdPrefix` | Letters before request numbers, like `EM` → `EM-1001` |
| `demoPin` | Owner PIN for the browser demo only (the real site has its own PIN, never in the code) |
| `services` | The starting list of services: English and Hindi name, fee (₹), documents needed (`"optional": true` for optional ones) and form fields |

The owner can change name, phone, UPI, hours, services and fees later from the dashboard. `client.json` sets the starting values.

## Files

| Path | What it is |
|---|---|
| `client.json` | **The only file you edit for a new shop** |
| `build.py` | Checks `client.json` and makes all the files below (`python build.py`) |
| `index.html` | The real website on the shop's domain. Until `google.customerLink` is filled in, it is a preview copy of the demo |
| `demo.html` | Browser demo, starts empty, nothing is uploaded anywhere. Owner PIN = `demoPin` |
| `apps-script/` | The Google Apps Script backend: `Code.gs`, `Core.gs`, `Config.gs`, `Index.html` (paste these into script.google.com) |
| `owner/index.html` | Owner page for the installed owner app and the browser |
| `catalogue-*.json`, `src/features/<version>/` | Made by the build. The customer page loads forms, tracking, chat, booking and payment only when they are opened. Keep older ones: open tabs may still use them |
| `src/pub-snapshot.json` | Optional copy of the live shop details and services (the `getPublic` reply). Shown at once while the live copy loads. Delete it when copying this site for another shop |
| `fonts/` | Mukta font files (see `fonts/README.md`) |
| `tests/` | `node --test tests/portal.test.mjs`. With Chrome and playwright-core: `node tests/browser.mjs` and `node tests/speed-browser.mjs` |
| `manifest.webmanifest`, `icon-*.png`, `owner-icon-*.png`, `apple-touch-icon.png`, `sw.js` | "Add to phone home screen" files. Icons are recoloured by the build (needs `pip install pillow`) |
| `CNAME` | Made from `domain` |
| `src/` | Source code the build uses. You do not need to edit it |
| `SETUP.md` | Owner's guide (English + Hindi): Google setup steps, security, chat, visits, reviews |

Developed by [www.pixeltocloud.com](https://www.pixeltocloud.com)
