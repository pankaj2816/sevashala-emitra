# New client setup (for PixelToCloud)

About 1 to 2 hours per shop, most of it waiting for the domain and HTTPS. You need: a computer with Python 3, your GitHub account, and 15 minutes on a call with the shop owner for the Google part.

**Collect from the owner first:** shop name, the small line under it (e.g. "eMitra Kendra" or "Cyber Cafe"), address, mobile / WhatsApp number, UPI ID, opening hours and days, services they offer with their fees, two brand colours they like, the domain they want, and their shop Gmail (or make a new one with them).

---

## 1. Copy the template

1. Open `github.com/pankaj2816/emitra-portal-template` → **Use this template** → **Create a new repository**.
2. Name it after the shop, e.g. `sevapoint-emitra`. Choose **Public**. (Free GitHub Pages needs a public repo. Nothing secret is in it: no PIN, no passwords, no customer data. All customer data lives in the shop's Google Drive.)
3. Clone it to your computer: `git clone https://github.com/pankaj2816/sevapoint-emitra`
4. Once only, on your computer: `pip install pillow` (used to colour the app icons), and Node.js 22 or newer. In each shop's folder run `npm ci --ignore-scripts` once (used to make the customer page smaller).

## 2. Configure `client.json`

Open `client.json` and fill in:

- `shop.name`, `shop.sub`, `shop.logoLetter` (1 or 2 English letters)
- `shop.address`, `shop.phone` (10-digit mobile), `shop.upiId` (e.g. `sevapoint@okaxis`)
- `shop.hours` (24-hour times; days 0 = Sunday … 6 = Saturday), `shop.visitBooking.on` if they want visit booking
- `colors.primary` (dark, for the header; white text sits on it), `colors.accent` (bright, for buttons), `colors.background` (very light)
- `services`: delete the ones they don't offer, change `fee`, add new ones by copying a block. Each `id` must be unique, lowercase, no spaces.
- Leave `domain`, `google.account` and `google.customerLink` empty for now.

Then run:

```
python build.py
```

It checks every value and tells you exactly what to fix. Open `demo.html` in your browser to check the look (owner PIN = `demoPin`, default `123456`).

Commit and push:

```
git add -A && git commit -m "Set up for Seva Point" && git push
```

In the repo on GitHub: **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)` → Save**. In a minute the preview is at `https://pankaj2816.github.io/sevapoint-emitra/`. You can send this link to the owner to approve the look before going live.

## 3. Google setup (with the owner, on a computer)

Do this logged in to **the shop's Gmail**, not yours, so the documents and data belong to the shop.

1. Turn on **2-Step Verification** for that Gmail (myaccount.google.com → Security).
2. Follow **SETUP.md → Steps 1 to 6**: new project on script.google.com, paste the 4 files from `apps-script/` (`Code.gs`, `Core.gs`, `Config.gs`, `Index.html`), run **setup**, then make the two deployments:
   - **Customers** link: Execute as **Me**, access **Anyone**
   - **Owner** link: Execute as **Me**, access **Only myself**
3. Also run **testEmail** once so chat and visit email alerts work.
4. Put the details in `client.json`:
   - `google.account`: the shop's Gmail
   - `google.customerLink`: the **Customers** link (ends in `/exec`)
5. Run `python build.py` again. Because `google.account` is now set, **paste the new `apps-script/Config.gs` into the Apps Script project** again, then **Deploy → Manage deployments → pencil → Version: New version → Deploy** for **both** deployments (the links stay the same).
6. Commit and push. `index.html` is now the live site, talking to the shop's Google account.

### 3B. Google sign-in for the owner login (needed for `/#owner`)

Owner login on the website has two steps: **Sign in with Google** as the shop Gmail (Google's account chooser, so other signed-in Gmails don't matter), then the **PIN**. Without this client ID, owner login on the website stays off. Free, about 5 minutes, signed in as the **shop Gmail**:

1. Open console.cloud.google.com (accept the Google Cloud terms the first time) → project menu → **New project**, name it e.g. `<shop> website` → **Create**, and select it.
2. Menu → **Google Auth Platform** (APIs & Services → OAuth consent screen) → **Get started**. App name: the shop name. Support email: the shop Gmail. Audience: **External**. Contact email: the shop Gmail. Agree → **Create**.
3. **Audience** → **Publish app** → Confirm (sign-in only asks for name and email, so Google needs no review).
4. **Clients** → **Create client** → type **Web application**, name `website`. **Authorized JavaScript origins** → add `https://<domain>` (exactly, no `/` at the end; add `https://www.<domain>` too for an own domain). **Create**, then copy the **Client ID** (ends in `.apps.googleusercontent.com`). It is not a secret.
5. Put it in `client.json` as `google.signInClientId`, run `python build.py`, paste the new `Code.gs` (first time only), `Config.gs` and `Index.html` into Apps Script, run **checkGoogleSignIn** once and **Allow** the new permission, then deploy a **New version** of **both** deployments. Commit and push.

Keep the **owner link** out of the repo and out of WhatsApp groups. Bookmark it on the owner's phone and PC only.

**Owner setup code:** when **setup** runs, the Execution log shows a 10-character **owner setup code**. Note it and give it only to the owner: they need it once, after signing in with Google, to create their PIN at `https://<domain>/#owner`. Lost it, or the owner forgot the PIN? Run **resetOwnerPin** in the editor for a new code.

**Signed in to several Gmails?** Google only opens the Apps Script editor and the Google owner link for the account signed in *first* in that browser ("Sorry, unable to open the file at present"). For your setup work use an Incognito window signed in to the shop Gmail only. Owners don't have this problem: they log in on the website at `/#owner`, where Google's account chooser lets them pick the shop Gmail.

## 4. Domain

### Option A: the shop's own domain

1. Buy the domain (e.g. `sevapoint.in`) and bill it at cost. Registering it in the shop's name is better for them; if you register it, keep the login in your password manager and note the renewal date.
2. At the domain seller's DNS settings add:

   | Type | Name / Host | Value |
   |---|---|---|
   | A | `@` | `185.199.108.153` |
   | A | `@` | `185.199.109.153` |
   | A | `@` | `185.199.110.153` |
   | A | `@` | `185.199.111.153` |
   | CNAME | `www` | `pankaj2816.github.io` |

   Delete any old "parking" A records for `@`.
3. In `client.json` set `"domain": "sevapoint.in"`, run `python build.py` (this writes the `CNAME` file), commit and push.
4. GitHub repo → **Settings → Pages → Custom domain** → `sevapoint.in` → Save. When the DNS check is green (minutes to a few hours), tick **Enforce HTTPS**.

### Option B: a free subdomain of pixeltocloud.com (no domain to buy)

Use this when the shop does not want its own domain yet, e.g. `sevashala.pixeltocloud.com`.

1. In `client.json` set `"domain": "sevashala.pixeltocloud.com"`, run `python build.py`, commit and push.
2. Wherever **pixeltocloud.com's DNS** is managed (the registrar, or Cloudflare / Hostinger if the nameservers point there), add **one** record:

   | Type | Name / Host | Value |
   |---|---|---|
   | CNAME | `sevashala` | `pankaj2816.github.io` |

   Only this one CNAME. No A records, and nothing else on pixeltocloud.com changes, so your main website keeps working. If the DNS is on Cloudflare, set the record to **DNS only** (grey cloud), or GitHub cannot issue the HTTPS certificate.
3. GitHub repo → **Settings → Pages → Custom domain** → `sevashala.pixeltocloud.com` → Save. When the check is green, tick **Enforce HTTPS**.
4. Once only, for safety: GitHub → your profile **Settings → Pages → Add a domain** → `pixeltocloud.com`, and add the TXT record GitHub shows. This "verifies" the domain so nobody else's GitHub repo can ever claim a `*.pixeltocloud.com` subdomain.

Each shop gets its own subdomain and its own repo. Later, if the shop buys its own domain, change `domain` in `client.json`, follow Option A, and delete the old CNAME record.

## 5. Hand over to the owner

1. On the owner's phone open `https://<domain>/#owner`, tap **Sign in with Google** and pick the shop Gmail, enter the **setup code**, and let the owner create their **PIN** (8 to 32 characters). You never need to know it. Bookmark `/#owner` on their phone and PC.
2. In **Settings**, check UPI ID, phone, shop hours, visit booking and paste the **Google review link** if they have a Google Business profile.
3. Show them: Requests, Chats, Visits, Services (change fees), Updates (notices and form last dates).
4. Give them SETUP.md (it has a Hindi section) or walk through it.

## 6. Go-live checklist

- [ ] `python build.py` shows **live Google link: yes** and no ERROR lines
- [ ] No "Your Shop Name" or sample text anywhere on the site
- [ ] `https://<domain>` opens with the padlock (HTTPS); for an own domain, `www.<domain>` also works
- [ ] Header shows the right name, logo letter and colours; footer shows address, phone and "Developed by www.pixeltocloud.com"
- [ ] Services and fees are correct, in English and हिंदी
- [ ] Send a test request from your phone with a photo: it appears in **Owner → Requests**, and the files are in the "eMitra portal data (private)" Drive folder
- [ ] From the owner side, send a form preview → sign on the customer side → **Pay by UPI** opens the UPI app with the shop's UPI ID and the right amount (cancel before paying, or pay ₹1 for a ₹1 test service)
- [ ] Start a chat as a customer: the owner gets the email alert and can reply
- [ ] Book a visit (if turned on) and see it in **Owner → Visits**
- [ ] "Add to phone" works on Android, with the shop-coloured icon
- [ ] `https://<domain>/#owner` first asks for Google sign-in; another Gmail is refused ("not the shop's Google account"); then it asks for the PIN; a wrong PIN is refused; the setup code no longer works after the PIN is set
- [ ] 2-Step Verification is on for the shop Gmail
- [ ] Delete the test request (Owner → request → delete) and test chat before handing over
- [ ] Note in your records: domain renewal date, shop Gmail, repo name, care-plan start date

## Updating a shop later

- **Change of fees, services, UPI, hours:** the owner does it in the dashboard. No code change.
- **Change of name, colours or domain:** edit `client.json`, `python build.py`, push. If the name changed, also paste the new `apps-script/Config.gs` and `Index.html` and deploy a new version.
- **New features from the template:** copy `src/`, `fonts/`, `tests/`, `sw.js`, `package.json`, `package-lock.json`, `build.py` and `apps-script/Code.gs` from the template into the shop's repo (keep their `client.json`), build, run `node --test tests/portal.test.mjs`, then paste the 4 `apps-script` files into their Apps Script project and deploy a new version of both links (Customers stays **Anyone**, Owner stays **Only myself**), then push the website.
