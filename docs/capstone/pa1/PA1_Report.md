# PA1 — Problem Definition and Related Work

**Project:** Alau Term — RU/KK website and internal CRM for industrial heating equipment sales and field service. **Team:** Galym Gapar Azamatuly (Gapo-7, SE-2418), Nurlan Ramazan (Tenma24, SE-2431). **Supervisor:** A. B. Kydyrbekova. **Repository:** github.com/Gapo-7/DIPLOMA · **YouTrack:** gapar1.youtrack.cloud/projects/ALAU · 17 Dec 2026.

## 1. Problem and Objectives

**Context.** Alau Term is an Almaty-based supplier of boilers, burners, automation and spare parts. It also sends engineers from Almaty across Kazakhstan for cleaning, repair and burner adjustment. At the start of the course, the project consisted only of a static RU/KK snapshot of the public site (1,234 of 2,252 pages) whose forms do not submit, plus pre-defence documents. No application code existed.

**Problem.** Customers cannot reliably submit and follow a sales or repair request in their own language. The current site cannot store any request, and none of the four reviewed competitors offers a Kazakh interface or a visible repair status (Section 2). Inside the company, nothing links a request to its manager, the assigned technician, the planned visit and its outcome. Requests can be lost between phone, WhatsApp and e-mail, reschedules are not traceable and overdue visits are not visible. *(The internal process is a working assumption to be confirmed with Alau Term in YouTrack ALAU-1/2.)* The difficulty is technical: connecting a bilingual public catalogue to an internal workflow with auditable status changes, conflict-free technician assignment and role-based access.

**Stakeholders:** customers (B2B boiler-room operators, building owners), sales/service managers, field technicians, administrator.

**Goal.** By week 10, deliver and evaluate a working RU/KK platform that links the public catalogue and request forms to a CRM for the sales pipeline and repair dispatch. Every request must be traceable from submission to closure.

| ID | Objective | Measurable target | Due |
|---|---|---|---|
| O1 | Confirm the real workflow with Alau Term; write testable requirements | Dated meeting note; ≥ 10 functional requirements, each with an acceptance test | Wk 3 (PA2) |
| O2 | Catalogue search and sales/repair forms that persist requests | 100% of valid test submissions stored with a number; invalid ones rejected | Wk 6 (PA3) |
| O3 | CRM pipeline and repair dispatch with audit trail and roles | Every status change stores actor and time; double-booking blocked; wrong-role access denied | Wk 6 (PA3) |
| O4 | Core journeys in RU and KK | 100% of core strings in both languages, reviewed by a Kazakh speaker | Wk 7 |
| O5 | Evaluate against baselines and criteria (Section 3) | Test report: acceptance, SUS, security, accessibility | Wk 8 (PA4) |

## 2. Critical Analysis of Literature and Existing Solutions

**Search protocol.** Crossref and OpenAlex (covering Elsevier, Emerald, MDPI, Taylor & Francis), searched 17 Dec 2026. 11 queries on CRM in SMEs, B2B industrial service, field technician scheduling, maintenance work management and usability; years 2018–2026 (plus one 2008 benchmark). Inclusion: peer-reviewed, DOI resolves, transferable to a work-management system. Result: 88 records screened, 10 retained.

| Ref | Key finding | Limitation | Implication for our project |
|---|---|---|---|
| [1] Mourtzis et al. | Industrial B2B buying involves many stakeholders and low trust; SMEs struggle with standard marketplaces | Conceptual only | Treat equipment and service as one process; build trust with visible request status |
| [2] Heikinheimo et al. | Digital platforms let B2B service suppliers serve larger networks with fewer sales resources | Large Finnish firms | One digital entry point helps only if the internal sales process is restructured around it |
| [3] Sellitto | Technical assistance and customer relations underperform their importance in after-sales | Single case, 7 managers | Repair dispatch, not only sales, must be a core CRM feature |
| [4] Pohludka & Štverková | CRM benefits SMEs when tied to a defined sales funnel | Czech SMEs, descriptive | Model Alau Term's own funnel stages before building screens |
| [5] Itani et al. | CRM raises B2B sales performance when it supports salespeople, alongside social/messenger channels | Self-reported survey | Screens must save managers time; WhatsApp requests should enter the record, not bypass it |
| [6] Qiu et al.; [7] Yu et al. | Technician routing and scheduling solved by optimisation models | Simulated data | Keep "who" and "when" as separate fields; optimisation out of scope for v1 |
| [8] Manenzhe et al. | Poor maintenance outcomes stem mainly from an undefined work-management process | Simulation | Explicit work-order states and allowed transitions are the core engineering element |
| [9] Lewis | SUS is the standard perceived-usability measure; 68 is the usual average | Perception only | Combine SUS ≥ 68 with task completion and time |

**Synthesis.** (a) *Process before tool:* [4], [5] and [8] show that CRM value comes from a defined process people actually use, so our status model must come from Alau Term's real workflow. (b) *Sales and service belong together* in industrial B2B [1]–[3], yet the competitors below treat service as a static page or a phone number. (c) Scheduling research [6], [7] is ahead of what a firm with a few technicians needs; we choose manual assignment with conflict detection and leave optimisation for later. (d) The evidence comes from the EU, US, Brazil and China; no study covers a Kazakh SME or RU/KK interfaces, so findings guide design and must be validated with users.

**Existing solutions** (desk review of public pages, 17 Dec 2026; no test enquiries were sent to avoid fake leads):

| Criterion | Flame Tech | EKSTRA | TEPLOSHOP | EnKo | Bitrix24 / amoCRM | Odoo CRM + Planning |
|---|---|---|---|---|---|---|
| Catalogue and search | Yes | Yes | Yes | Yes | No catalogue (Bitrix site builder needs migration) | Extra website app |
| Own repair service | Yes | Partners only | Not found | Yes | — | — |
| Online service request | Form | Phone/WhatsApp | Callback | Phone/e-mail | Via forms/messengers | Via forms |
| Kazakh interface | No | No | No | No | Not verified | Not verified |
| Customer sees repair status | No | No | No | No | No | No |
| Field visit scheduling | Not visible | Not visible | Not visible | Not visible | Tasks, needs configuration / none | Yes, with conflict warnings |
| Cost, control | — | — | — | — | Subscription, vendor cloud | Per-user plans or self-host |

**Gap.** No reviewed supplier provides a Kazakh interface, a trackable repair request, or a link from a web request to a field visit. Off-the-shelf CRMs cover the sales pipeline (Odoo also covers scheduling). Adopting one would still require configuration, recurring per-user cost, migration of the bilingual catalogue and integration with the public site, and would give no own engineering contribution. We therefore build a focused system on a mature framework and keep a configured off-the-shelf CRM as a comparison baseline.

**Technology choice** (weighted criteria: built-in auth and roles 20, admin UI 15, i18n 15, relational integrity 15, team experience 15, secure defaults 10, deployment 10): **Django + PostgreSQL 92/100**, FastAPI + React 63, Express + MongoDB 50. Django provides permissions, an admin interface, RU/KK internationalisation and CSRF protection out of the box [12]. PostgreSQL enforces relations and transactions for the history records and provides catalogue full-text search [13].

## 3. Scope and Success Criteria

**Scope for 10 weeks (≈ 300 team hours).** *Must:* catalogue and search; sales and repair requests; sales pipeline (New → Contacted → Quoted → Won/Lost); technician assignment with time-conflict check; visit statuses with timestamped history; roles (public, manager, admin); validation, CSRF, no secrets or real data in Git. *Should:* RU/KK for core journeys; e-mail notification that never loses a request; WCAG 2.2 AA on core screens; mobile layout (360 px). *Could:* CRM reports, load test, full catalogue migration. *Won't:* online payment, 1C/ERP, route optimisation, technician mobile app. *Assumptions:* fictional demo data only; managers enter technician events in v1; stages confirmed with Alau Term by PA2.

**Beyond CRUD:** a status state machine with an append-only audit trail, assignment conflict detection, object-level role access, a bilingual content model and duplicate-safe form submission.

**Baselines:** B0 — current company process (time to assign a technician, share of requests with an owner; *not yet measured*, ALAU-3); B1 — static site, where 0% of requests are stored; B2 — configured Odoo/Bitrix24 trial for the same three manager tasks.

| ID | Success criterion | Target | Method |
|---|---|---|---|
| SC1 | Must requirements work | 100% of acceptance tests pass in CI | Automated tests |
| SC2 | End-to-end traceability | Form → CRM case → assignment → visit → closed, with full history | Scripted E2E test, demo |
| SC3 | Requests persist (vs B1 = 0%) | 100% of ≥ 20 RU/KK test submissions stored | Scripted test |
| SC4 | Usability | ≥ 5 participants; ≥ 80% task completion; mean SUS ≥ 68 [9], [10] | Moderated test |
| SC5 | Security | 0 high/critical issues in OWASP ASVS L1 checks and dependency scan [11] | Checklist, scanner |
| SC6 | Accessibility and language | 0 failures of selected WCAG 2.2 AA criteria; 100% RU/KK string parity | Checker, keyboard pass, review |

**Responsibilities (YouTrack).** Ramazan (ALAU-4/6): literature, competitor analysis and this report. Gapar (ALAU-1–3): customer evidence, requirements and technology check. Both review each other's pull requests.

**AI statement.** Claude Opus 5.5 (Anthropic) was used on 17 Dec 2026 for database queries, the desk review and drafting. No data was invented: unconfirmed facts are marked as assumptions. Prompts are logged in `docs/ai-log.md`; the team verified the sources and pages through the PR review.

## References

[1] D. Mourtzis, J. Angelopoulos, N. Panopoulos, "A survey of digital B2B platforms and marketplaces for purchasing industrial product service systems," *Procedia CIRP*, vol. 97, pp. 331–336, 2021, doi: 10.1016/j.procir.2020.05.246.
[2] M. Heikinheimo, P. Hautamäki, S. Julkunen, J. P. Koponen, "B2B service sales on a digital multi-sided platform," *Ind. Mark. Manag.*, vol. 116, pp. 26–39, 2024, doi: 10.1016/j.indmarman.2023.11.006.
[3] M. A. Sellitto, "The after-sales strategy of an industrial equipment manufacturer: evaluation and control," *Int. J. Qual. Reliab. Manag.*, vol. 38, no. 7, pp. 1593–1613, 2021, doi: 10.1108/IJQRM-11-2019-0339.
[4] M. Pohludka, H. Štverková, "The best practice of CRM implementation for small- and medium-sized enterprises," *Adm. Sci.*, vol. 9, no. 1, 22, 2019, doi: 10.3390/admsci9010022.
[5] O. S. Itani, A. Kalra, J. Riley, "Complementary effects of CRM and social media on customer co-creation and sales performance in B2B firms," *Inf. Manag.*, vol. 59, no. 3, 103621, 2022, doi: 10.1016/j.im.2022.103621.
[6] H. Qiu, J. Wang, D. Wang, Y. Yin, "Service-oriented multi-skilled technician routing and scheduling problem for medical equipment maintenance with sudden breakdown," *Adv. Eng. Inform.*, vol. 57, 102090, 2023, doi: 10.1016/j.aei.2023.102090.
[7] V. F. Yu et al., "The field technician scheduling problem with experience-dependent service times," *Mathematics*, vol. 11, no. 21, 4562, 2023, doi: 10.3390/math11214562.
[8] M. Manenzhe, A. Telukdarie, M. Munsamy, "Maintenance work management process model: incorporating system dynamics and 4IR technologies," *J. Qual. Maint. Eng.*, vol. 29, no. 5, pp. 88–119, 2023, doi: 10.1108/JQME-10-2022-0063.
[9] J. R. Lewis, "The System Usability Scale: Past, present, and future," *Int. J. Hum.–Comput. Interact.*, vol. 34, no. 7, pp. 577–590, 2018, doi: 10.1080/10447318.2018.1455307.
[10] A. Bangor, P. T. Kortum, J. T. Miller, "An empirical evaluation of the System Usability Scale," *Int. J. Hum.–Comput. Interact.*, vol. 24, no. 6, pp. 574–594, 2008, doi: 10.1080/10447310802205776.
[11] OWASP, "Application Security Verification Standard." https://owasp.org/www-project-application-security-verification-standard/ ; W3C, "WCAG 2.2," https://www.w3.org/TR/WCAG22/
[12] Django documentation, "Internationalization and localization," https://docs.djangoproject.com/en/5.2/topics/i18n/
[13] PostgreSQL documentation, "Full Text Search," https://www.postgresql.org/docs/current/textsearch.html
Reviewed sites (17 Dec 2026): flame-tech.kz, vectortepla.kz, teploshop.kz, enko.kz, bitrix24.com/prices, amocrm.ru, odoo.com/app/planning, odoo.com/pricing.
