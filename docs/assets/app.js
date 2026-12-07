// Calculator logic. Each <form data-calc="name"> recalculates on every input.
(function () {
  const money = (n) => (isFinite(n) ? n : 0).toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
  const money2 = (n) => (isFinite(n) ? n : 0).toLocaleString("en-US", { style: "currency", currency: "USD", minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const pct = (n) => (isFinite(n) ? n : 0).toLocaleString("en-US", { style: "percent", maximumFractionDigits: 1 });
  const num = (form, name) => { const v = parseFloat(form.elements[name].value); return isFinite(v) ? v : 0; };
  const set = (id, text) => { const el = document.getElementById(id); if (el) el.textContent = text; };

  const calcs = {
    // Hourly rate needed to hit a take-home income target.
    rate(f) {
      const takeHome = num(f, "income");
      const expenses = num(f, "expenses");
      const taxRate = num(f, "tax") / 100;
      const weeksOff = num(f, "weeksOff");
      const hoursPerWeek = num(f, "hours");
      const billablePct = num(f, "billable") / 100;
      const profit = num(f, "profit") / 100;
      const preTax = taxRate < 1 ? takeHome / (1 - taxRate) : 0;
      const revenue = (preTax + expenses) * (1 + profit);
      const billableHours = Math.max(0, 52 - weeksOff) * hoursPerWeek * billablePct;
      const hourly = billableHours > 0 ? revenue / billableHours : 0;
      set("r-hourly", money2(hourly));
      set("r-day", money(hourly * hoursPerWeek * billablePct / 5));
      set("r-revenue", money(revenue));
      set("r-pretax", money(preTax));
      set("r-taxes", money(preTax - takeHome));
      set("r-hours", Math.round(billableHours).toLocaleString("en-US") + " hrs");
      set("r-month", money(revenue / 12));
    },

    // Fixed-price project quote.
    quote(f) {
      const hours = num(f, "hours");
      const rate = num(f, "rate");
      const buffer = num(f, "buffer") / 100;
      const revisions = num(f, "revisions");
      const revisionHours = num(f, "revisionHours");
      const costs = num(f, "costs");
      const rush = f.elements.rush.value === "1" ? num(f, "rushPct") / 100 : 0;
      const deposit = num(f, "deposit") / 100;
      const base = hours * rate;
      const bufferAmt = base * buffer;
      const revAmt = revisions * revisionHours * rate;
      const subtotal = base + bufferAmt + revAmt + costs;
      const rushAmt = subtotal * rush;
      const total = subtotal + rushAmt;
      set("q-total", money(total));
      set("q-base", money(base));
      set("q-buffer", money(bufferAmt));
      set("q-rev", money(revAmt));
      set("q-costs", money(costs));
      set("q-rush", money(rushAmt));
      set("q-deposit", money(total * deposit));
      const totalHours = hours * (1 + buffer) + revisions * revisionHours;
      set("q-effective", totalHours > 0 ? money2((total - costs) / totalHours) + "/hr" : "-");
    },

    // US self-employment quarterly tax estimate (simplified).
    tax(f) {
      const income = num(f, "income");
      const expenses = num(f, "expenses");
      const incomeRate = num(f, "incomeRate") / 100;
      const stateRate = num(f, "stateRate") / 100;
      const ssCap = num(f, "ssCap");
      const net = Math.max(0, income - expenses);
      const seBase = net * 0.9235;
      // Social Security 12.4% up to the wage base, Medicare 2.9% on everything.
      const seTax = Math.min(seBase, ssCap) * 0.124 + seBase * 0.029;
      const halfSe = seTax / 2; // deductible for income tax
      const taxable = Math.max(0, net - halfSe);
      const fed = taxable * incomeRate;
      const state = taxable * stateRate;
      const total = seTax + fed + state;
      set("t-quarter", money(total / 4));
      set("t-net", money(net));
      set("t-se", money(seTax));
      set("t-fed", money(fed));
      set("t-state", money(state));
      set("t-total", money(total));
      set("t-pct", net > 0 ? pct(total / net) : "-");
      set("t-month", money(total / 12));
    },

    // Convert between hourly, daily, weekly, monthly and annual rates.
    convert(f) {
      const amount = num(f, "amount");
      const unit = f.elements.unit.value;
      const hpd = num(f, "hoursPerDay");
      const dpw = num(f, "daysPerWeek");
      const weeks = num(f, "weeks");
      const perHour = { hour: 1, day: hpd, week: hpd * dpw, month: (hpd * dpw * weeks) / 12, year: hpd * dpw * weeks };
      const hourly = perHour[unit] > 0 ? amount / perHour[unit] : 0;
      set("c-hour", money2(hourly));
      set("c-day", money(hourly * perHour.day));
      set("c-week", money(hourly * perHour.week));
      set("c-month", money(hourly * perHour.month));
      set("c-year", money(hourly * perHour.year));
    },

    // Late fee on an overdue invoice.
    late(f) {
      const amount = num(f, "amount");
      const monthly = num(f, "monthlyPct") / 100;
      const flat = num(f, "flat");
      const due = new Date(f.elements.due.value);
      const paid = f.elements.paid.value ? new Date(f.elements.paid.value) : new Date();
      const daysLate = isNaN(due) ? 0 : Math.max(0, Math.floor((paid - due) / 86400000));
      const interest = amount * monthly * (daysLate / 30);
      const fee = daysLate > 0 ? interest + flat : 0;
      set("l-days", daysLate + (daysLate === 1 ? " day" : " days"));
      set("l-interest", money2(daysLate > 0 ? interest : 0));
      set("l-flat", money2(daysLate > 0 ? flat : 0));
      set("l-fee", money2(fee));
      set("l-total", money2(amount + fee));
    },
  };

  // Date inputs with data-days-ago default to that many days before today.
  document.querySelectorAll("input[data-days-ago]").forEach((el) => {
    if (el.value) return;
    const d = new Date(Date.now() - Number(el.dataset.daysAgo) * 86400000);
    el.value = d.toISOString().slice(0, 10);
  });

  document.querySelectorAll("form[data-calc]").forEach((form) => {
    const fn = calcs[form.dataset.calc];
    if (!fn) return;
    form.addEventListener("input", () => fn(form));
    form.addEventListener("submit", (e) => e.preventDefault());
    fn(form);
  });
})();
