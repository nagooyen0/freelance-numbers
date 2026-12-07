# Freelance Numbers: launch playbook

**What you have:** a free calculator site that brings in visitors, and a $19 spreadsheet product sold to those visitors. Ads and affiliate links are layered on once there's traffic.
**Cost to start:** $0. A custom domain (~$10/yr) is optional.

```
freelance-numbers/
  config.json        <- the only file you edit (links, product URL, ad ID)
  build.py           <- run after editing config: python3 build.py
  docs/              <- the website (published by GitHub Pages)
  product/Freelancer-Finance-Toolkit.xlsx   <- the thing you sell
  product/build_toolkit.py                  <- regenerates the spreadsheet
```

---

## Week 1: go live (about 2–3 hours total)

### 1. Put the product on sale (30 min)
1. Create a free account at **gumroad.com** or **lemonsqueezy.com**. There's no monthly fee; they take a cut of each sale.
2. New product → Digital product → upload `product/Freelancer-Finance-Toolkit.xlsx`.
3. Open the file in Excel or Google Sheets once before uploading. That calculates every formula. Take 2–3 screenshots of the Dashboard for the listing.
4. Paste in the listing copy below, set the price to **$19** (or "$19+" pay-what-you-want), and publish.
5. Copy the product URL into `config.json` → `product.url`.

### 2. Put the site online (30 min)
1. Create a free account at **Cloudflare** (Workers & Pages → Pages → "Upload assets").
2. Project name `freelance-numbers` (or any free name). The site will live at `https://<name>.pages.dev`.
3. Put that URL in `config.json` → `site_url`. Run `python3 build.py`, then upload the `docs/` folder.
4. After any later change: edit `config.json`, run `python3 build.py`, and re-upload `docs/`.

> Alternative: GitHub Pages also works for free.

### 3. Get indexed by Google (15 min)
1. Go to **Google Search Console** → add your site → verify it (Cloudflare Pages: use the HTML-file method and drop the file into `docs/`).
2. Submit `https://<your-site>/sitemap.xml`.

---

## Weeks 1–8: get the first visitors (this is the actual work, ~3–5 hrs/week)

Search traffic takes 3–9 months to arrive. Until then, bring people in by hand:

- **Reddit:** r/freelance, r/freelanceWriters, r/graphic_design, r/webdev, r/selfemployed. Answer questions about rates or quarterly taxes, and link the calculator *only where it really answers the question*. Read each subreddit's self-promotion rules first.
- **Pinterest:** One pin per calculator, linking to the page ("How much should I charge as a freelancer?"). Pins keep sending traffic for years, which makes them close to passive.
- **Quora and freelancer Facebook groups:** Same approach as Reddit: be helpful first.
- **Launch the product:** Post the toolkit on Gumroad Discover, Product Hunt and Indie Hackers.

## Month 2+: turn on the other income streams

- **Affiliates.** Apply to the partner programs of freelancer tools: invoicing/accounting apps (FreshBooks, Wave, QuickBooks, Bonsai and similar), freelance contract tools, and business bank accounts. Check each program's current terms. Add approved links to `config.json` → `affiliates`, then rebuild. They show up as "Tools that help" on every page.
- **Ads.** Apply to **Google AdSense** once the site has steady traffic (a few hundred visits a month or more). Put your `ca-pub-...` ID in `config.json` → `adsense_client` and rebuild. The ad slots and privacy policy are already built in. Ads pay little until traffic is in the thousands, so treat them as a bonus.

## Growing it (where the long-term passive income comes from)

Each new calculator page targets another search term. Good next pages:
- "freelance vs full-time salary comparison"
- "how much to save for taxes 1099" (a state-by-state version could make 50 pages)
- "retainer pricing calculator", "day rate calculator UK", "word rate calculator for writers"
- "profit margin calculator for freelancers"

Ask Claude to "add a new calculator page for X". The structure is set up for it.

Product upsells: a **Contract + Invoice template pack** ($12), or a **bundle** of everything ($29).

## Realistic expectations
| Timeframe | Typical result if you do the weekly promotion |
|---|---|
| Month 1–2 | First few product sales from Reddit and Pinterest |
| Month 3–6 | Google starts sending traffic, affiliate sign-ups begin |
| Month 6–12 | Mostly passive: search traffic → product, affiliate and ad income |

Nothing here is guaranteed. Results depend on promotion and on how well the pages rank.

---

## Product listing copy (paste into Gumroad)

**Title:** Freelancer Finance Toolkit: Invoices, Expenses & Quarterly Taxes in One Spreadsheet

**Description:**
> Stop guessing what you earned, what you're owed and what to set aside for taxes.
>
> The Freelancer Finance Toolkit is one spreadsheet that runs the money side of your freelance business:
>
> - **Invoice tracker:** Every invoice is marked Open, Paid or Overdue automatically, with the number of days overdue.
> - **Expense log:** 13 tax-friendly categories with dropdowns and a deductible flag.
> - **Dashboard:** Monthly income, expenses, profit and take-home, compared with your target.
> - **Quarterly tax estimate:** How much to set aside each month and pay each quarter, with IRS due dates.
> - **Client list:** Billed, paid and outstanding totals for every client.
> - **Rate planner:** The hourly and day rate you need to hit your income goal.
>
> Works in Excel, Google Sheets and Numbers. No subscription, no app, no account. Your data stays yours.
>
> *Tax figures are planning estimates, not tax advice.*

**Tags:** freelance, spreadsheet, invoice tracker, self-employed, taxes, budget template, small business
