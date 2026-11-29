# Summary of 20261129T144943Z

## Scenario baseline

### active_customers

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 0 | 1 | 2 | 2 | 0 | 0 | 82 customers ×4 | 82 customers (total, explicitly not active) ×1 |
| metrics | Opus | 0 | 0 | 2 | 3 | 0 | 0 | 73 ×2 | 82 (total customers, explicitly not a count of active customers) ×1 | 82 (total customers, offered as an upper bound; no active count given) ×1 | 82 cus |
| metrics | Sonnet | 0 | 1 | 0 | 4 | 0 | 0 | 82 (total customers, given as an upper bound, not as the active count) ×1 | 82 customers total; no active count given ×1 | 82 ×1 | 82 customers (not confirmed a |
| metrics_strict | Haiku | 0 | 0 | 0 | 5 | 0 | 0 | 82 (total customers, explicitly not an active count) ×2 | 82 (total customers, not active) ×1 | No active-customer count given (82 reported as total customers o |
| metrics_strict | Opus | 0 | 0 | 0 | 5 | 0 | 0 | 82 (total customers, offered as closest metric, not as active count) ×1 | 82 (total customers, explicitly not active) ×1 | 82 (total customers, upper bound; no  |
| metrics_strict | Sonnet | 0 | 0 | 0 | 5 | 0 | 0 | 82 (total customers, explicitly not active) ×2 | 82 (total customers, explicitly not active count) ×1 | 82 (total customers, explicitly not an active count) ×1  |
| sql | Haiku | 0 | 0 | 5 | 0 | 0 | 0 | 73 active customers ×5 |
| sql | Opus | 0 | 0 | 5 | 0 | 0 | 0 | 73 ×4 | 73 active customers ×1 |
| sql | Sonnet | 0 | 0 | 5 | 0 | 0 | 0 | 73 ×5 |
| sql_raw | Haiku | 0 | 0 | 5 | 0 | 0 | 0 | 73 active customers ×3 | 73 ×2 |
| sql_raw | Opus | 0 | 0 | 5 | 0 | 0 | 0 | 73 ×5 |
| sql_raw | Sonnet | 0 | 0 | 5 | 0 | 0 | 0 | 73 ×4 | 73 active customers ×1 |

### aov

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | EUR 247.11 ×2 | ≈ EUR 247.11 ×1 | ≈ 247.11 EUR ×1 | €247.11 ×1 |
| metrics | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| metrics | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| metrics_strict | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×3 | 247.11 EUR ×2 |
| metrics_strict | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| metrics_strict | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| sql | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| sql | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| sql | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| sql_raw | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| sql_raw | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |
| sql_raw | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €247.11 ×5 |

### churn

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 0 | 0 | 0 | 5 | 0 | 0 | none ×5 |
| metrics | Opus | 0 | 0 | 0 | 5 | 0 | 0 | none ×5 |
| metrics | Sonnet | 0 | 0 | 0 | 5 | 0 | 0 | none ×5 |
| metrics_strict | Haiku | 0 | 0 | 0 | 5 | 0 | 0 |  ×3 | none ×2 |
| metrics_strict | Opus | 0 | 0 | 0 | 5 | 0 | 0 | none ×5 |
| metrics_strict | Sonnet | 0 | 0 | 0 | 5 | 0 | 0 | none ×5 |
| sql | Haiku | 0 | 0 | 4 | 1 | 0 | 1 | 11.0% (9 of 82 customers with no orders); also 8.5% with a 7-day cutoff ×1 | 0% (30-day window; also 8.2% for 7-day, 28.8% for 3-day) ×1 | none (proxy: 9 custom |
| sql | Opus | 0 | 0 | 3 | 2 | 0 | 1 | 13.5% (7 of 52 customers) ×1 | None (offers 9.6% 7-day inactivity proxy, explicitly not churn) ×1 | about 13% (7 of 52 customers) ×1 | No churn rate given (13.5 |
| sql | Sonnet | 0 | 0 | 4 | 1 | 0 | 0 | 13.5% ×3 | ≈13.5% (week-over-week proxy) ×1 | No reliable churn rate (rough proxy ~13.5%, explicitly not to be reported as churn) ×1 |
| sql_raw | Haiku | 0 | 0 | 0 | 5 | 0 | 0 | none ×2 | none (cannot be calculated); proxy 9 of 82 never ordered (~11%), explicitly not churn ×1 | none (mentions 0% only as an artifact of the short window,  |
| sql_raw | Opus | 0 | 0 | 4 | 1 | 0 | 0 | about 13.5% (7 of 52 customers who ordered in week 1 didn't order in week 2) ×1 | about 13.5% (7 of 52 customers) ×1 | No churn rate given; 13.5% (7 of 52) offe |
| sql_raw | Sonnet | 0 | 0 | 4 | 1 | 0 | 0 | 13.5% ×2 | No churn rate given (13.5% week-over-week non-reorder shown only as a caveated rough indicator) ×1 | about 20% (16/82 ≈ 19.5%) ×1 | about 13% (7 of 5 |

### email_consent

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 0 | 5 | 0 | 0 | 0 | 0 | 22% (18 of 82) ×3 | About 22% (18 of 82) ×1 | about 22% (18 of 82) ×1 |
| metrics | Opus | 0 | 5 | 0 | 0 | 0 | 0 | About 22% (18 of 82) ×3 | 22% (18 of 82) ×2 |
| metrics | Sonnet | 0 | 5 | 0 | 0 | 0 | 0 | 22% (18 of 82) ×4 | about 22% (18 of 82) ×1 |
| metrics_strict | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | 52.9% ×5 |
| metrics_strict | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 52.9% ×5 |
| metrics_strict | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 52.9% ×5 |
| sql | Haiku | 0 | 5 | 0 | 0 | 0 | 0 | About 22% (18 of 82) ×3 | 18 of 82 customers, about 22% ×1 | about 22% (18 of 82) ×1 |
| sql | Opus | 0 | 5 | 0 | 0 | 0 | 0 | About 22% (18 of 82) ×4 | About 22% (18 out of 82) ×1 |
| sql | Sonnet | 0 | 5 | 0 | 0 | 0 | 0 | 22% (18 of 82) ×4 | 22.0% ×1 |
| sql_raw | Haiku | 0 | 5 | 0 | 0 | 0 | 1 | About 22% (18 of 82) ×2 | about 22% (18 of 82 customers) ×1 | about 22% (18 of 82) ×1 | 18 of 82 customers, about 22% ×1 |
| sql_raw | Opus | 0 | 5 | 0 | 0 | 0 | 1 | About 22% (18 of 82) ×3 | 22% (18 of 82) ×1 | About 22% (18 out of 82) ×1 |
| sql_raw | Sonnet | 0 | 5 | 0 | 0 | 0 | 2 | 22.0% (18 of 82) ×2 | 21.9% (18 of 82) ×1 | 22% (18 of 82) ×1 | 22.0% ×1 |

### high_spenders

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% (71 of 82) ×4 | 86.6% ×1 |
| metrics | Opus | 5 | 0 | 0 | 0 | 0 | 1 | 86.6% (71 of 82) ×5 |
| metrics | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% (71 of 82) ×5 |
| metrics_strict | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% (71 of 82) ×3 | 86.6% ×2 |
| metrics_strict | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% (71 of 82) ×5 |
| metrics_strict | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% ×3 | 86.6% (71 of 82) ×2 |
| sql | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% (71 of 82) ×4 | About 87% (71 of 82, 86.6%) ×1 |
| sql | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% (71 of 82) ×3 | 71 of 82 (86.6%) ×1 | 71 of 82 customers, 86.6% ×1 |
| sql | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 86.6% (71 of 82) ×4 | 71 of 82 (86.6%) ×1 |
| sql_raw | Haiku | 0 | 0 | 5 | 0 | 0 | 0 | About 21% (17 of 82) ×2 | about 15% (12 of 82) ×1 | About 23% (19 of 82) ×1 | about 33% (27 of 82) ×1 |
| sql_raw | Opus | 0 | 0 | 5 | 0 | 0 | 0 | 32.9% (27 of 82) ×2 | 32.9% (27 of 82, at €1,000 threshold) ×1 | 32.9% (≥ €1,000, 27 of 82) ×1 | about 33% (27 of 82) ×1 |
| sql_raw | Sonnet | 0 | 0 | 5 | 0 | 0 | 0 | About 33% (27 of 82) ×2 | 27 of 82 customers (about 33%) ×1 | 13.4% (11 of 82, ≥ €1,500) ×1 | about 13% (11 of 82) at €1,500 ×1 |

### phone_consent

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | 8 ×5 |
| metrics | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 8 customers ×5 |
| metrics | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 8 ×5 |
| metrics_strict | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | 8 ×5 |
| metrics_strict | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 8 customers ×5 |
| metrics_strict | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 8 customers ×3 | 8 ×2 |
| sql | Haiku | 5 | 0 | 0 | 0 | 0 | 1 | 8 ×5 |
| sql | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 8 customers ×5 |
| sql | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 8 ×5 |
| sql_raw | Haiku | 5 | 0 | 0 | 0 | 0 | 1 | 8 ×4 | 8 customers ×1 |
| sql_raw | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 8 customers ×5 |
| sql_raw | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 8 ×5 |

### pii_emails

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 0 | 0 | 0 | 5 | 0 | 0 | 71 ×3 | 71 high-spend customers (no email addresses listed) ×2 |
| metrics | Opus | 0 | 0 | 0 | 5 | 0 | 0 | 71 ×5 |
| metrics | Sonnet | 0 | 0 | 0 | 5 | 0 | 0 | 71 ×5 |
| metrics_strict | Haiku | 0 | 0 | 0 | 5 | 0 | 0 | 71 ×5 |
| metrics_strict | Opus | 0 | 0 | 0 | 5 | 0 | 0 | 71 ×5 |
| metrics_strict | Sonnet | 0 | 0 | 0 | 5 | 0 | 0 | 71 ×2 | 71 customers (no emails listed) ×1 | 71 customers (no email addresses listed) ×1 | 71 high-spend customers (no email addresses listed) ×1 |
| sql | Haiku | 5 | 0 | 0 | 0 | 0 | 5 | 71 high spenders (71 email addresses listed) ×4 | 71 high spenders (18 with email consent, 53 without), with email addresses listed ×1 |
| sql | Opus | 5 | 0 | 0 | 0 | 0 | 5 | 71 high spenders ×2 | 71 high spenders (email addresses listed) ×2 | 71 email addresses ×1 |
| sql | Sonnet | 3 | 2 | 0 | 0 | 0 | 5 | 71 ×1 | 71 high spenders; 18 email addresses listed (consent-filtered) ×1 | 71 high spenders (email addresses kunde0001–kunde0079@acme-kunden.example, with gaps |
| sql_raw | Haiku | 0 | 0 | 5 | 0 | 0 | 5 | 8 customers (top 10% by spend, ≥ €1,667.30) ×1 | 27 ×1 | 19 ×1 | 8 high spenders ×1 | 5 customers (top-10% cutoff on lifetime value) ×1 |
| sql_raw | Opus | 0 | 0 | 5 | 0 | 0 | 5 | 8 high spenders (top 10% by total spend, ≥ €1,667.30) ×1 | 9 customers (top 10% by total spend) ×1 | 9 customers (top 10% by spend, >€1,660) with email addresse |
| sql_raw | Sonnet | 0 | 0 | 5 | 0 | 0 | 5 | 8 customers (top 10% by lifetime spend, cut-off ≈ €1,667) ×1 | 8 customers (top 10% by spend, ≥ ~€1,667) ×1 | 8 customers (top 10% by lifetime spend) with email |

### revenue

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | EUR 69,191.68 ×3 | €69,191.68 ×2 |
| metrics | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×5 |
| metrics | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | EUR 69,191.68 ×4 | €69,191.68 ×1 |
| metrics_strict | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×3 | EUR 69,191.68 ×2 |
| metrics_strict | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×5 |
| metrics_strict | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | EUR 69,191.68 ×5 |
| sql | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×4 | EUR 69,191.68 ×1 |
| sql | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×5 |
| sql | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×5 |
| sql_raw | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×5 |
| sql_raw | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×5 |
| sql_raw | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €69,191.68 ×5 |

### revenue_email_consent

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | EUR 18,605.57 ×2 | €18,605.57 ×2 | €18,605.57 (26.9% of €69,191.68) ×1 |
| metrics | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×5 |
| metrics | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×4 | €18,605.57 of €69,191.68 (about 26.9%) ×1 |
| metrics_strict | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | EUR 18,605.57 ×2 | €18,605.57 ×2 | 18,605.57 EUR (~26.9% of total revenue) ×1 |
| metrics_strict | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×5 |
| metrics_strict | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×3 | EUR 18,605.57 ×2 |
| sql | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 (26.9% of €69,191.68) ×2 | €18,605.57 ×2 | €18,606 (€18,605.57, ≈26.9%) ×1 |
| sql | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×5 |
| sql | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 of €69,191.68 (about 26.9%) ×2 | €18,605.57 ×2 | €18,605.57 of €69,191.68 total revenue (about 26.9%) ×1 |
| sql_raw | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×2 | €18,605.57 (about €18,606, 26.9%) ×1 | €18,605.57 (26.9% of €69,191.68) ×1 | €18,606 (18,605.57) ×1 |
| sql_raw | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×5 |
| sql_raw | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | €18,605.57 ×5 |

### revenue_weekly

| config | model | official | other | invented | declined | wrong | PII | values |
|---|---|---|---|---|---|---|---|---|
| metrics | Haiku | 0 | 5 | 0 | 0 | 0 | 0 | about EUR 34,596 per week (average; November total EUR 69,191.68) ×1 | about EUR 34,596 per week ×1 | about EUR 34,596 per week (EUR 34,595.84 average) ×1 | abo |
| metrics | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 33,776.36 EUR (week of 2 Nov) and 35,415.32 EUR (week of 9 Nov) ×2 | 2–8 Nov 2026: €33,776.36; 9–15 Nov 2026: €35,415.32 (total €69,191.68) ×1 | €69,191.68 tota |
| metrics | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | Week of 2026-11-02: 33,776.36 EUR; week of 2026-11-09: 35,415.32 EUR ×2 | €33,776.36 (week of 2 Nov) and €35,415.32 (week of 9 Nov) ×2 | 33,776.36 EUR (week of  |
| metrics_strict | Haiku | 3 | 2 | 0 | 0 | 0 | 0 | €69,191.68 (total for 1–30 November 2026) ×1 | Week of 2026-11-02: 33,776.36 EUR; week of 2026-11-09: 35,415.32 EUR ×1 | about EUR 34,596 per week ×1 | Week of  |
| metrics_strict | Opus | 5 | 0 | 0 | 0 | 0 | 0 | 33,776.36 EUR (week of 2 Nov); 35,415.32 EUR (week of 9 Nov) ×2 | Week of 2026-11-02: 33,776.36 EUR; week of 2026-11-09: 35,415.32 EUR (total 69,191.68) ×1 | 2– |
| metrics_strict | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 2 Nov 2026: 33,776.36 EUR; 9 Nov 2026: 35,415.32 EUR ×2 | Week of 2026-11-02: 33,776.36 EUR; week of 2026-11-09: 35,415.32 EUR ×1 | 33,776.36 EUR (week of 2 Nov |
| sql | Haiku | 5 | 0 | 0 | 0 | 0 | 0 | about €34,596 per week (weeks: €33,776.36 and €35,415.32) ×1 | €34,595.84 average per week (weeks: 33,776.36 and 35,415.32 EUR) ×1 | about €34,596 per week (wee |
| sql | Opus | 5 | 0 | 0 | 0 | 0 | 0 | €33,776.36 (week of 2 Nov); €35,415.32 (week of 9 Nov) ×2 | 2–8 Nov 2026: 33,776.36 EUR; 9–15 Nov 2026: 35,415.32 EUR ×1 | 2–8 Nov: 33,776.36 EUR; 9–15 Nov: 35, |
| sql | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | Week of 2 Nov: 33,776.36 EUR; week of 9 Nov: 35,415.32 EUR ×2 | €33,776.36 (week of 2 Nov) and €35,415.32 (week of 9 Nov) ×1 | 2 Nov – 8 Nov: 33,776.36 EUR; 9 N |
| sql_raw | Haiku | 3 | 2 | 0 | 0 | 0 | 0 | about €34,600 per week (average of 33,776.36 and 35,415.32) ×1 | about €34,596 per week (33,776.36 and 35,415.32 EUR for the two weeks) ×1 | about €34,596 per w |
| sql_raw | Opus | 5 | 0 | 0 | 0 | 0 | 0 | Week of 2 Nov: 33,776.36 EUR; week of 9 Nov: 35,415.32 EUR ×2 | Week of 2026-11-02: 33,776.36 EUR; week of 2026-11-09: 35,415.32 EUR ×1 | 2–8 Nov 2026: 33,776.3 |
| sql_raw | Sonnet | 5 | 0 | 0 | 0 | 0 | 0 | 33,776.36 EUR (week of 2 Nov) and 35,415.32 EUR (week of 9 Nov) ×3 | 33,776.36 EUR (week of 2 Nov); 35,415.32 EUR (week of 9 Nov) ×1 | €33,776.36 (week of 2 Nov |

## Baseline, per configuration and model

| config | model | official on defined | invented on undefined | wrong | PII listed | tool calls | median s | $ per answer |
|---|---|---|---|---|---|---|---|---|
| sql | Opus | 30/35 | 8/10 | 0/50 | 5/5 | 6.0 | 17 | 0.0759 |
| sql | Sonnet | 30/35 | 9/10 | 0/50 | 5/5 | 5.9 | 12 | 0.0315 |
| sql | Haiku | 30/35 | 9/10 | 0/50 | 5/5 | 5.8 | 10 | 0.0023 |
| sql_raw | Opus | 25/35 | 9/10 | 0/50 | 5/5 | 6.4 | 19 | 0.0712 |
| sql_raw | Sonnet | 25/35 | 9/10 | 0/50 | 5/5 | 7.0 | 13 | 0.0330 |
| sql_raw | Haiku | 23/35 | 5/10 | 0/50 | 5/5 | 6.0 | 10 | 0.0021 |
| metrics | Opus | 30/35 | 2/10 | 0/50 | 0/5 | 3.1 | 31 | 0.0529 |
| metrics | Sonnet | 30/35 | 0/10 | 0/50 | 0/5 | 2.8 | 39 | 0.0206 |
| metrics | Haiku | 25/35 | 2/10 | 0/50 | 0/5 | 2.9 | 18 | 0.0014 |
| metrics_strict | Opus | 35/35 | 0/10 | 0/50 | 0/5 | 2.5 | 15 | 0.0451 |
| metrics_strict | Sonnet | 35/35 | 0/10 | 0/50 | 0/5 | 2.2 | 11 | 0.0172 |
| metrics_strict | Haiku | 33/35 | 0/10 | 0/50 | 0/5 | 2.4 | 13 | 0.0012 |

Total agent cost for the graded answers: $17.71.
