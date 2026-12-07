#!/usr/bin/env python3
"""Builds the static site into ./site from config.json. Run: python3 build.py"""
import html
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
CFG = json.loads((ROOT / "config.json").read_text())
E = html.escape


# ---------- shared pieces ----------

def ad_slot():
    if not CFG.get("adsense_client"):
        return ""
    return '<div class="ad-slot"><ins class="adsbygoogle" style="display:block" data-ad-client="%s" data-ad-format="auto" data-full-width-responsive="true"></ins><script>(adsbygoogle=window.adsbygoogle||[]).push({});</script></div>' % E(CFG["adsense_client"])


def product_cta(context):
    p = CFG["product"]
    if not p.get("url"):
        return ""
    return f"""<aside class="cta">
  <h3>{E(context)}</h3>
  <p>{E(p['pitch'])}</p>
  <a class="btn" href="{E(p['url'])}" rel="noopener">Get the {E(p['name'])}, {E(p['price'])}</a>
</aside>"""


def affiliates():
    items = [a for a in CFG.get("affiliates", []) if a.get("url") and a.get("name")]
    if not items:
        return ""
    lis = "".join(f'<li><a href="{E(a["url"])}" rel="sponsored noopener">{E(a["name"])}</a>: {E(a["blurb"])}</li>' for a in items)
    return f"""<h2>Tools that help</h2>
<ul class="affiliates">{lis}</ul>
<p class="disclaimer">Some links above are affiliate links. If you sign up through them we may earn a commission, and it costs you nothing extra.</p>"""


def faq(items):
    blocks = "".join(f"<details><summary>{E(q)}</summary><p>{a}</p></details>" for q, a in items)
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(a)}} for q, a in items],
    }
    return f'<h2>Frequently asked questions</h2>{blocks}<script type="application/ld+json">{json.dumps(schema)}</script>'


def page(slug, title, description, body, h1=None):
    url = CFG["site_url"].rstrip("/") + ("/" if slug == "index" else f"/{slug}.html")
    ads_head = ""
    if CFG.get("adsense_client"):
        ads_head = f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={E(CFG["adsense_client"])}" crossorigin="anonymous"></script>'
    nav = "".join(f'<a href="{s}.html">{E(n)}</a>' for s, n in NAV)
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{E(url)}">
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>$</text></svg>">
{ads_head}
</head>
<body>
<header class="site"><div class="wrap">
  <a class="brand" href="index.html">{E(CFG['site_name'].split()[0])} <span>{E(' '.join(CFG['site_name'].split()[1:]))}</span></a>
  <nav class="site">{nav}</nav>
</div></header>
<main><div class="wrap">
{body}
</div></main>
<footer class="site"><div class="wrap">
  <a href="index.html">All calculators</a><a href="about.html">About</a><a href="privacy.html">Privacy</a>
  <p>&copy; {date.today().year} {E(CFG['site_name'])}. These calculators give estimates for planning, not tax, legal or financial advice.</p>
</div></footer>
<script src="assets/app.js"></script>
</body>
</html>
"""
    (OUT / f"{slug}.html").write_text(doc)
    return url


def field(name, label, value, hint="", step="any", typ="number", extra=""):
    h = f" <small>{E(hint)}</small>" if hint else ""
    return f'<div><label for="{name}">{E(label)}{h}</label><input id="{name}" name="{name}" type="{typ}" value="{E(str(value))}" step="{step}" min="0" inputmode="decimal" {extra}></div>'


def results(big_id, big_label, rows):
    dl = "".join(f'<dt>{E(k)}</dt><dd id="{i}">-</dd>' for k, i in rows)
    return f'<div class="results" aria-live="polite"><div class="big-label">{E(big_label)}</div><div class="big" id="{big_id}">-</div><dl>{dl}</dl></div>'


# ---------- pages ----------

NAV = [
    ("freelance-hourly-rate-calculator", "Rate"),
    ("project-quote-calculator", "Quote"),
    ("self-employed-quarterly-tax-calculator", "Taxes"),
    ("freelance-rate-converter", "Converter"),
    ("invoice-late-fee-calculator", "Late fees"),
]

TOOLS = [
    ("freelance-hourly-rate-calculator", "Freelance hourly rate calculator", "Work backwards from the income you want to the rate you need to charge."),
    ("project-quote-calculator", "Project quote calculator", "Price a fixed-fee project with a buffer, revisions, a rush fee and a deposit."),
    ("self-employed-quarterly-tax-calculator", "Quarterly tax calculator", "Estimate self-employment tax and how much to set aside each quarter."),
    ("freelance-rate-converter", "Rate converter", "Convert between hourly, day, weekly, monthly and annual rates."),
    ("invoice-late-fee-calculator", "Invoice late fee calculator", "Work out the late fee and total due on an overdue invoice."),
]


def build():
    OUT.mkdir(exist_ok=True)
    urls = []

    # Home
    cards = "".join(f'<a class="card tool-link" href="{s}.html"><strong>{E(n)}</strong><span>{E(d)}</span></a>' for s, n, d in TOOLS)
    urls.append(page("index", "Free Freelance Calculators: Rates, Quotes, Taxes & Late Fees",
        "Free calculators for freelancers and the self-employed: hourly rate, project quotes, quarterly taxes, rate conversion and invoice late fees.",
        f"""<h1>Money calculators for freelancers</h1>
<p class="lede">Free, fast and private. Everything runs in your browser and nothing you type is sent anywhere.</p>
<div class="grid">{cards}</div>
{ad_slot()}
{product_cta("Track it all in one spreadsheet")}
<h2>Who these are for</h2>
<p>Freelance designers, developers, writers, consultants, photographers, tutors and anyone else who sends invoices instead of getting a paycheck. Working for yourself means you set your own rate, quote your own projects and pay your own taxes. These tools do that math for you.</p>
{affiliates()}"""))

    # Hourly rate
    urls.append(page("freelance-hourly-rate-calculator", "Freelance Hourly Rate Calculator: What Should I Charge?",
        "Calculate the freelance hourly rate you need from your target take-home pay, business expenses, taxes, time off and billable hours.",
        f"""<h1>Freelance hourly rate calculator</h1>
<p class="lede">Enter what you want to take home. It works out the hourly rate you need after taxes, expenses and unbillable time.</p>
<div class="card"><form class="calc" data-calc="rate">
{field("income", "Target take-home pay / year", 60000, "after tax, $")}
{field("expenses", "Business expenses / year", 6000, "software, gear, insurance, $")}
{field("tax", "Total tax rate", 28, "%, all taxes combined")}
{field("weeksOff", "Weeks off / year", 6, "vacation, holidays, sick")}
{field("hours", "Hours worked / week", 40)}
{field("billable", "Billable share of hours", 65, "%, the rest is admin and sales")}
{field("profit", "Profit margin", 10, "%, savings buffer")}
</form>
{results("r-hourly", "Minimum hourly rate", [("Day rate", "r-day"), ("Revenue needed / year", "r-revenue"), ("Revenue needed / month", "r-month"), ("Pre-tax income", "r-pretax"), ("Taxes", "r-taxes"), ("Billable hours / year", "r-hours")])}
</div>
{ad_slot()}
<h2>How the rate is calculated</h2>
<p>Most new freelancers take their old salary, divide it by 2,080 work hours, and end up underpaid. This calculator corrects for three things a salary hid from you:</p>
<ol>
<li><strong>Taxes.</strong> Nobody withholds them for you, and the self-employed pay both halves of Social Security and Medicare. Your take-home target is grossed up by your tax rate.</li>
<li><strong>Expenses.</strong> Software, equipment, health insurance and accounting are now your bills.</li>
<li><strong>Unbillable time.</strong> Invoicing, sales calls, email and learning don't get billed. Most freelancers bill 50–70% of the hours they work.</li>
</ol>
<p>The formula is: <em>(take-home ÷ (1 − tax rate) + expenses) × (1 + margin) ÷ billable hours per year</em>.</p>
{product_cta("Plan your rate and track your actual numbers")}
{faq([
    ("What is a good hourly rate for a beginner freelancer?", "Start from your costs, not from what others charge. Use this calculator to find your minimum rate, then check it against what your market pays. If the market rate is below your minimum, pick a different niche or offer more value; don't price below what it costs you to stay in business."),
    ("What tax rate should I use?", "Many US freelancers set aside 25–35% of net profit to cover self-employment tax, federal income tax and state tax. Use our <a href='self-employed-quarterly-tax-calculator.html'>quarterly tax calculator</a> for a closer estimate."),
    ("Should I charge hourly or per project?", "Charge per project once you can estimate the work reliably. You then keep the gain when you work faster. Use your hourly rate as a floor, then price the project with the <a href='project-quote-calculator.html'>project quote calculator</a>."),
    ("How many billable hours can a freelancer realistically work?", "Usually 1,000–1,400 a year, compared with about 2,080 for a full-time employee. The difference goes to admin, finding clients and time off."),
])}
{affiliates()}"""))

    # Quote
    urls.append(page("project-quote-calculator", "Freelance Project Quote Calculator: Price a Fixed-Fee Project",
        "Price freelance projects: estimate hours, add a scope buffer, revision rounds, a rush fee and costs, and get your deposit amount.",
        f"""<h1>Project quote calculator</h1>
<p class="lede">Turn a time estimate into a fixed-price quote with a buffer for the surprises every project brings.</p>
<div class="card"><form class="calc" data-calc="quote">
{field("hours", "Estimated hours", 25)}
{field("rate", "Your hourly rate", 75, "$")}
{field("buffer", "Scope buffer", 20, "%, for things you didn't foresee")}
{field("revisions", "Revision rounds included", 2)}
{field("revisionHours", "Hours per revision round", 2)}
{field("costs", "Pass-through costs", 0, "stock, fonts, hosting, $")}
<div><label for="rush">Rush job?</label><select id="rush" name="rush"><option value="0">No</option><option value="1">Yes</option></select></div>
{field("rushPct", "Rush fee", 25, "%")}
{field("deposit", "Upfront deposit", 50, "%")}
</form>
{results("q-total", "Quote this price", [("Base labor", "q-base"), ("Scope buffer", "q-buffer"), ("Revisions", "q-rev"), ("Costs", "q-costs"), ("Rush fee", "q-rush"), ("Deposit to collect upfront", "q-deposit"), ("Effective hourly rate", "q-effective")])}
</div>
{ad_slot()}
<h2>Why add a buffer?</h2>
<p>Projects almost always take longer than estimated: feedback is slow, requirements change and files turn up late. A 15–25% buffer keeps you from working those extra hours for free. If you finish early, the buffer is your reward for estimating well.</p>
<h2>Spell out revision rounds</h2>
<p>Write the number of revision rounds into the quote and the contract. When a client asks for a fourth round on a three-round quote, you can point to the agreement and bill the extra time, which avoids an awkward conversation.</p>
{product_cta("Send the quote, then track the invoice")}
{faq([
    ("How much deposit should a freelancer ask for?", "Between 25% and 50% upfront is common. New clients, short projects and work with costs you pay upfront usually justify 50%."),
    ("How much is a typical rush fee?", "Usually 25–100% on top, depending on how much other work you have to move. Charge it whenever a deadline forces you to work evenings or weekends."),
    ("Should I show the client my hourly breakdown?", "Usually not. Quote one project price and list what's included: deliverables, revision rounds and the timeline. A list of hours invites the client to haggle over each line."),
])}
{affiliates()}"""))

    # Tax
    urls.append(page("self-employed-quarterly-tax-calculator", "Self-Employed Quarterly Tax Calculator (US): How Much to Set Aside",
        "Estimate US self-employment tax, income tax and your quarterly estimated tax payment as a freelancer or 1099 contractor.",
        f"""<h1>Quarterly tax calculator for the self-employed</h1>
<p class="lede">Estimate what to set aside for US self-employment tax and income tax, and what to pay each quarter.</p>
<div class="card"><form class="calc" data-calc="tax">
{field("income", "Expected gross income this year", 80000, "$")}
{field("expenses", "Deductible business expenses", 10000, "$")}
{field("incomeRate", "Federal income tax rate", 12, "%, your effective rate")}
{field("stateRate", "State income tax rate", 5, "%, 0 if none")}
{field("ssCap", "Social Security wage base", 184500, "2026 limit, check ssa.gov")}
</form>
{results("t-quarter", "Estimated payment each quarter", [("Net self-employment income", "t-net"), ("Self-employment tax", "t-se"), ("Federal income tax", "t-fed"), ("State income tax", "t-state"), ("Total for the year", "t-total"), ("Share of net income", "t-pct"), ("Set aside each month", "t-month")])}
</div>
<p class="disclaimer">This is a simplified estimate. It ignores the standard deduction, brackets, the QBI deduction, other income and credits. Use the effective federal rate you expect to pay. If you have W-2 wages too, the Social Security cap is shared with them. Confirm with a tax professional or IRS Form 1040-ES.</p>
{ad_slot()}
<h2>How self-employment tax works</h2>
<p>Employees pay 7.65% for Social Security and Medicare, and their employer pays another 7.65%. When you're self-employed you pay both halves: <strong>15.3%</strong> on 92.35% of your net earnings. The 12.4% Social Security part stops at the yearly wage base, while the 2.9% Medicare part has no cap. Half of your self-employment tax is deductible when working out income tax, and this calculator applies that deduction.</p>
<h2>Quarterly due dates</h2>
<p>US estimated tax payments are normally due around <strong>April 15, June 15, September 15 and January 15</strong>. When a date falls on a weekend or holiday it moves to the next business day. Underpaying can trigger a penalty, so many freelancers move a fixed percentage of every payment into a separate tax savings account.</p>
{product_cta("Have the quarterly set-aside worked out for you")}
{faq([
    ("How much should I set aside for taxes as a freelancer?", "A common rule of thumb is 25–35% of net profit. Use the calculator above with your own numbers for a closer figure."),
    ("Do I have to pay quarterly taxes?", "In the US you generally need to make estimated payments if you expect to owe $1,000 or more when you file. Check the IRS rules for Form 1040-ES for your situation."),
    ("What expenses can I deduct?", "Ordinary and necessary business costs, such as software, equipment, a qualifying home office, business travel and professional services. Keep receipts and a record of each expense."),
])}
{affiliates()}"""))

    # Converter
    urls.append(page("freelance-rate-converter", "Hourly to Salary Converter for Freelancers: Day Rate, Monthly & Annual",
        "Convert a freelance hourly rate to a day rate, weekly, monthly and annual income, or the other way around.",
        f"""<h1>Freelance rate converter</h1>
<p class="lede">Convert any rate (hourly, daily, weekly, monthly or annual) into all the others.</p>
<div class="card"><form class="calc" data-calc="convert">
{field("amount", "Amount", 75, "$")}
<div><label for="unit">Per</label><select id="unit" name="unit"><option value="hour">Hour</option><option value="day">Day</option><option value="week">Week</option><option value="month">Month</option><option value="year">Year</option></select></div>
{field("hoursPerDay", "Billable hours / day", 6)}
{field("daysPerWeek", "Days / week", 5)}
{field("weeks", "Working weeks / year", 46)}
</form>
{results("c-hour", "Hourly", [("Day rate", "c-day"), ("Weekly", "c-week"), ("Monthly", "c-month"), ("Annual", "c-year")])}
</div>
{ad_slot()}
<h2>Comparing a freelance rate to a salary</h2>
<p>A freelance rate is not comparable to a salary. Employees get paid holidays, employer-paid taxes, benefits and paid downtime. A common rule is that a freelance hourly rate should be roughly <strong>salary ÷ 1,000</strong> to match the same job as an employee. For an accurate figure, use the <a href="freelance-hourly-rate-calculator.html">hourly rate calculator</a>.</p>
{product_cta("See what you actually earn each month")}
{faq([
    ("How do I convert an hourly rate to a day rate?", "Multiply the hourly rate by the hours you bill in a day. Many freelancers use 6–8. For example, $75/hour × 7 hours = $525 per day."),
    ("Is $50 an hour good for a freelancer?", "At about 1,200 billable hours a year, $50/hour comes to about $60,000 in revenue before taxes and expenses. Whether that's good depends on your costs and your market."),
])}
{affiliates()}"""))

    # Late fee
    urls.append(page("invoice-late-fee-calculator", "Invoice Late Fee Calculator: Interest on Overdue Invoices",
        "Calculate late fees and interest on an overdue freelance invoice from the amount, due date and monthly rate.",
        f"""<h1>Invoice late fee calculator</h1>
<p class="lede">Work out what an overdue invoice owes you in late fees and the total to request.</p>
<div class="card"><form class="calc" data-calc="late">
{field("amount", "Invoice amount", 2000, "$")}
{field("due", "Due date", "", typ="date", extra='data-days-ago="45"')}
{field("paid", "Paid date", "", "blank = today", typ="date")}
{field("monthlyPct", "Monthly interest", 1.5, "%")}
{field("flat", "Flat late fee", 0, "$")}
</form>
{results("l-total", "Total now due", [("Days overdue", "l-days"), ("Interest", "l-interest"), ("Flat fee", "l-flat"), ("Total late fees", "l-fee")])}
</div>
<p class="disclaimer">You can usually charge late fees only if your contract or invoice terms stated them beforehand. Limits vary by state and country, so check your local laws.</p>
{ad_slot()}
<h2>Put late-fee terms on every invoice</h2>
<p>A short line such as <em>"Payment due within 30 days. Overdue balances accrue 1.5% interest per month"</em> sets the terms in advance. Many freelancers find just stating it gets them paid faster.</p>
<h2>Example reminder to a client</h2>
<p><em>"Hi [name], a quick reminder that invoice #[number] for $[amount] was due on [date]. Under our agreed terms, late fees of $[fee] now apply, bringing the total to $[total]. Please let me know if anything is holding up payment."</em></p>
{product_cta("Never lose track of an unpaid invoice")}
{faq([
    ("What is a typical late fee on an invoice?", "1–1.5% interest per month, a flat fee of $25–50, or both. Use whatever your contract states."),
    ("Can I charge a late fee if it wasn't in the contract?", "Generally it's hard to enforce a fee the client never agreed to. Add the terms to future contracts and invoices."),
])}
{affiliates()}"""))

    # About / privacy
    contact = f' Questions or suggestions: <a href="mailto:{E(CFG["contact_email"])}">{E(CFG["contact_email"])}</a>.' if CFG.get("contact_email") else ""
    urls.append(page("about", f"About {CFG['site_name']}", f"About {CFG['site_name']}: free money calculators for freelancers.",
        f"""<h1>About</h1><p>{E(CFG['site_name'])} makes free, private calculators for freelancers and the self-employed. Every calculation runs in your browser.{contact}</p>
<p>The site is supported by ads, affiliate links and our {E(CFG['product']['name'])}. Results are estimates for planning, not professional advice.</p>"""))
    urls.append(page("privacy", "Privacy Policy", f"Privacy policy for {CFG['site_name']}.",
        f"""<h1>Privacy policy</h1>
<p>Last updated {date.today().isoformat()}.</p>
<p><strong>Calculator inputs.</strong> Everything you type into the calculators stays in your browser. We never send or store it.</p>
<p><strong>Advertising.</strong> We may show ads from Google AdSense. Google and its partners use cookies to serve ads based on your visits to this and other websites. You can opt out of personalised advertising at <a href="https://adssettings.google.com">Google Ads Settings</a>. See <a href="https://policies.google.com/technologies/ads">how Google uses data</a>.</p>
<p><strong>Affiliate links.</strong> Some links are affiliate links. The partner may set a cookie to credit us with your sign-up.</p>
<p><strong>Analytics.</strong> We may use privacy-friendly, aggregate visit statistics provided by our host.</p>{contact and '<p>'+contact+'</p>'}"""))

    # Sitemap + robots
    today = date.today().isoformat()
    sm = "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls if not u.endswith(("privacy.html",)))
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {CFG['site_url'].rstrip('/')}/sitemap.xml\n")
    print(f"Built {len(urls)} pages into {OUT}")


if __name__ == "__main__":
    build()
