# PA1 — Problem Definition and Related Work

**Course:** CP 2026 Capstone Project, Astana IT University, academic year 2026–2027
**Project:** Alau Term — a bilingual (RU/KK) public website with an internal CRM for industrial heating equipment sales and field service
**Official diploma topic:** Development of a digital platform for industrial heating equipment sales and services
**Team:** Galym Gapar Azamatuly (`Gapo-7`, SE-2418); Nurlan Ramazan (`Tenma24`, SE-2431)
**Supervisor:** Aigerim Balgabayevna Kydyrbekova
**Repository:** https://github.com/Gapo-7/DIPLOMA · **Task board:** https://gapar1.youtrack.cloud/projects/ALAU
**Version:** draft 1, 17 December 2026

> **Status markers used in this report.** *Confirmed* means that the fact is backed by a public page, a repository file or a cited publication. *Assumed* means that it is a working hypothesis which still has to be confirmed by Alau Term staff; YouTrack issues ALAU-1 to ALAU-3 track this. *Not measured* means that no data exists yet. No value in this report was invented to fill a gap.

---

## 1. Starting point of the course (prior-work snapshot)

The syllabus assesses only work done during the course. The table below records what already existed when the course started. The repository tag `capstone-start` (to be created on the current `main`) freezes this state.

| Artefact (before 14 Dec 2026) | State | Counts as finished product? |
|---|---|---|
| Static RU/KK snapshot of the Alau Term public site (`prototype/snapshot/`), imported in 7 reviewed PRs (Stages 1–7) | 1,234 of 2,252 sitemap pages saved; forms do not submit; some pages and images are missing | No. It is a visual prototype and content source |
| Pre-defence package of 20 October 2026: proposal, 12 references, 4-supplier matrix, F-01…F-10 and N-01…N-06, three Mermaid diagrams | Draft. Most competitor cells were "Unconfirmed" | No. It is the input for this assignment |
| YouTrack project ALAU with issues ALAU-1…ALAU-15 | ALAU-7 done; the other 14 open, including customer confirmation (ALAU-1), interviews (ALAU-2) and baseline figures (ALAU-3) | — |
| Application code (Django), database, CRM | Not started | — |

**New in PA1:** all four competitor profiles were re-checked against live pages (the "Unconfirmed" cells are now closed); off-the-shelf CRM and field-service products were added; the literature search follows a documented protocol; the evidence matrix is new; baselines are explicit; the technology choice uses weighted criteria; scope is prioritised for 10 weeks; success criteria are measurable. One reference error from October was also corrected (Section 8).

---

## 2. Problem definition

### 2.1 Context

Alau Term is an Almaty-based supplier of industrial heating equipment: boilers, burners, automation, pumps and spare parts. It also provides an engineering service (cleaning, maintenance, repair and burner adjustment) with field visits from Almaty to other regions of Kazakhstan. Its public site offers a catalogue, a quotation request with an attached Excel/PDF specification, spare-part selection by photo, a city selector and RU/KK language versions *(confirmed: public pages in the repository snapshot)*.

### 2.2 Problem statement

**For customers**, the route from "I need this boiler" or "my burner is broken" to a concrete answer is unreliable. In the current snapshot, the request forms do not store or forward anything: the pages are static and have no server, so no submitted request can reach staff *(confirmed: `docs/import-notes.md`)*. Across the four comparable suppliers reviewed in Section 3.4, none shows the customer the status of a repair request, and none offers a Kazakh-language interface *(confirmed, desk review of 17 Dec 2026)*.

**Inside the company**, there is no single record that links a sales enquiry or repair request to its responsible manager, the assigned field technician, the planned visit and the visit outcome *(assumed, ALAU-1/ALAU-2)*. Without such a record, requests can be lost between channels (phone, WhatsApp, e-mail, web). Visit reschedules cannot be traced, and management cannot see open workload or overdue visits.

**Problem statement.** *Alau Term's customers cannot reliably submit and follow a sales or repair request in their own language. Its staff have no single, access-controlled and auditable record that carries each request from first contact to sale or to a completed field visit.*

The problem is a software problem rather than a marketing one. Its difficulty lies in connecting a public bilingual catalogue to an internal workflow while keeping status changes auditable, preventing conflicting technician assignments and restricting data by role.

### 2.3 Stakeholders

| Stakeholder | Need | How involved |
|---|---|---|
| Customer (B2B: boiler-room operators, building owners, contractors) | Find equipment or a spare part; request a quote or a repair in RU or KK; know what happens next | Usability test participants (Section 6) |
| Sales / service manager | One queue of enquiries and repair cases; assign owner and technician; see history | Interview (ALAU-2); acceptance tests |
| Field technician | Clear assignment, time and address; a way to report departure, arrival and result | Interview (ALAU-2); in v1, managers enter events reported by the technician *(assumed)* |
| Administrator / owner | Control catalogue, users and roles; overview of open work | Company representative (ALAU-1) |
| Supervisor and course instructor | Verifiable engineering result | Reviews at PA2, MTR, ETR |

### 2.4 Goal and objectives

**Goal.** By week 10 of the course, implement and evaluate a working RU/KK web platform for Alau Term. It links the public catalogue and request forms to an internal CRM for the sales pipeline and repair dispatch. Every request must be traceable from submission to closure.

| ID | Objective (SMART) | Measure and target | Due |
|---|---|---|---|
| O1 | Confirm the real sales and repair workflow with Alau Term and turn it into prioritised, testable requirements | Dated meeting note; SRS with ≥ 10 functional requirements, each with an acceptance test (ISO/IEC/IEEE 29148 quality attributes [15]) | Week 3 (PA2) |
| O2 | Implement public catalogue search and sales/repair request forms that persist every valid request | 100% of valid test submissions stored with a unique number; invalid submissions rejected with field errors | Week 6 (PA3) |
| O3 | Implement the CRM sales pipeline and repair dispatch with an auditable status history and role-based access | Every status change stores actor and timestamp; technician double-booking is blocked; anonymous and wrong-role access denied on 100% of tested CRM URLs | Week 6 (PA3) |
| O4 | Deliver the core customer journeys in both RU and KK | 100% of labels and messages in the core journeys exist in both languages and are reviewed by a Kazakh speaker | Week 7 |
| O5 | Evaluate the system against the baselines and the success criteria in Section 6 | Test report with usability (SUS), security, accessibility and acceptance results | Week 8 (PA4) |
| O6 | Package a reproducible release | Clean-environment setup from the README succeeds; tagged release | Week 9–10 (ETR) |

---

## 3. Related work and existing solutions

### 3.1 Literature search protocol

| Item | Value |
|---|---|
| Date of search | 17 December 2026 |
| Indexes and sources | Crossref metadata API and OpenAlex (both index Scopus/WoS-level publishers: Elsevier, Emerald, MDPI, Taylor & Francis, Wiley); full texts and abstracts on publisher sites; Google Scholar for citation checks |
| Queries (11) | "field service management technician scheduling dispatch"; "field service management literature review"; "maintenance work order management information system"; "CRM adoption small and medium enterprises"; "customer relationship management system implementation SME performance"; "CRM implementation failure critical success factors"; "B2B sales lead management CRM process"; "after-sales service industrial equipment digital platform"; "System Usability Scale benchmark interpretation"; "website localization multilingual users trust"; "digitalization small business Kazakhstan" |
| Period | 2018–2026; one earlier classic paper (2008) kept because it defines the SUS benchmark used in Section 6 |
| Inclusion | Peer-reviewed journal or conference paper; DOI resolves; addresses CRM/sales processes, B2B industrial service, field technician work management, SME digitalisation or usability/accessibility evaluation |
| Exclusion | No peer review or unclear venue; predatory-looking journals; consumer-only e-commerce without transferable method; pure optimisation papers with no link to a work-management process; duplicates |
| Result | 88 records screened (8 per query), 12 retained (Table 3.2); duplicates removed by DOI; each retained DOI resolved through OpenAlex on the search date |

### 3.2 Evidence matrix

| Ref | Context and method | Key finding | Limitation | Implication for Alau Term |
|---|---|---|---|---|
| [1] Mourtzis et al., 2021 | Survey of digital B2B platforms for industrial product-service systems; conceptual framework | Industrial B2B buying is more complex than B2C: several stakeholders, low trust and high costs for SMEs slow down standard e-marketplaces | Conceptual, no field evaluation | Treat equipment and follow-up service as one linked process; build trust through visible request status, not only a catalogue |
| [2] Heikinheimo et al., 2024 | Longitudinal multiple case study of 4 B2B service suppliers adopting digital platforms | Platforms let suppliers manage larger networks with fewer sales resources and change the sales structure | Large firms in Finland; strategic level, not software | A small supplier can still gain from one digital entry point, but only if the internal sales process is restructured around it |
| [3] Sellitto, 2021 | Industrial equipment manufacturer (Brazil); focus group with 7 managers; 24 after-sales indicators | Technical assistance and customer relationships underperform relative to their importance; the recommended shift is toward field service and customer-focused relationships | Single case; managers' perceptions | Field service is a strategic weak point in this industry, which supports making repair dispatch, not only sales, a core CRM feature |
| [4] Pohludka & Štverková, 2019 | Survey of CRM use in Czech SMEs plus a best-practice case | A functional CRM is a competitive advantage for SMEs when tied to a defined sales funnel | Czech context; descriptive statistics | Model Alau Term's own funnel stages (New → Contacted → Quoted → Won/Lost) before building screens |
| [5] Itani et al., 2022 | Survey of B2B salespeople; structural equation modelling | CRM use improves sales performance when it supports salespeople's autonomy and competence, together with social-media channels | Self-reported data; US sample | CRM screens must save managers time; messenger channels (WhatsApp) should feed into the record, not bypass it |
| [6] Qiu et al., 2023 | Optimisation model for multi-skilled technician routing with sudden breakdowns (medical equipment) | Skill matching and urgent re-planning matter in maintenance dispatch | Algorithmic, simulated data | Store technician skills and case urgency in the data model; automatic optimisation is out of scope for v1 (Section 5) |
| [7] Yu et al., 2023 | MILP and iterated local search for field technician scheduling with experience-dependent service times | Matching tasks to technicians and sequencing them are separate sub-problems | Benchmark instances, no deployed system | Keep assignment (who) and scheduling (when) as separate fields, so optimisation can be added later |
| [8] Manenzhe et al., 2023 | System-dynamics model of maintenance work management | Poor maintenance outcomes come mainly from the lack of a clearly defined work-management process | Simulation; large asset operators | Define explicit work-order states and allowed transitions; this is the core engineering element of the CRM |
| [9] Kergroach, 2020 | OECD policy perspective on SME digitalisation | SMEs lag in digital adoption; tools must match their capacity | Policy essay, not empirical | Keep the system simple for a small team; avoid ERP-scale features |
| [10] Lewis, 2018 | Review of 30+ years of SUS research | SUS is the most widely used standardised measure of perceived usability and is reliable; a score of 68 is the commonly used average reference | Measures perception, not task success | Use SUS together with task completion and time (Section 6) |
| [11] Bangor et al., 2008 | Analysis of about 10 years of SUS data | Adjective rating scale for SUS scores; the mean score across products was about 70 | Older data; mainly US products | Interpret results with the adjective scale; together with [10], supports a target of mean SUS ≥ 68 |
| [12] Bercaru & Popescu, 2024 | PRISMA systematic review of accessibility techniques for online platforms | Speech technologies are mature; many accessibility gaps remain | Focus on assistive AI tools, less on forms and navigation | Limited direct value; use WCAG 2.2 [13] as the operational standard instead |

### 3.3 Critical synthesis

1. **Process before tool.** Studies [4], [5] and [8] agree that CRM value comes from a clearly defined process that people actually use, not from the software itself. For this project, the state model of sales leads and work orders has to be confirmed with Alau Term (ALAU-1/2) before implementation. A system that copies a generic funnel would repeat the failure mode described in [8].
2. **Sales and service are one relationship in industrial B2B.** [1], [2] and [3] show that in industrial equipment the service relationship matters as much as the sale. The reviewed Kazakhstani suppliers (Section 3.4) treat service as a static text page or a phone number. This is the strongest argument for linking the public request, the CRM case and the field visit in one record.
3. **Scheduling research is ahead of what a small firm needs.** [6] and [7] solve routing and scheduling with mathematical optimisation. This is valuable but disproportionate for a company with a few technicians and no reliable data yet. The project therefore uses manual assignment with conflict detection and keeps the data model ready for later optimisation. This is a conscious scope decision, not a gap in the analysis.
4. **Evaluation needs both perception and performance.** [10] and [11] justify SUS as the perceived-usability measure. Task completion, time and errors are added because SUS alone does not show whether a repair request actually reaches the CRM.
5. **Weak spots of the evidence base.** Most studies come from the EU, the US, Brazil or China, and none studies a Kazakhstani industrial SME or RU/KK bilingual interfaces. Conclusions are therefore used as design guidance and must be checked with Alau Term staff and customers.

### 3.4 Existing solutions

**Method.** Desk review of public web pages on 17 December 2026. The team checked the presence of a language switch and `html lang`, forms and their fields, search, cart, customer account, service pages and messenger links. Limitations: competitors' internal CRMs are not visible; no test enquiries were sent, to avoid creating fake leads for real businesses; "No" means "not found on public pages".

**A. Kazakhstani suppliers of heating equipment**

| Criterion | Flame Tech (Almaty) | EKSTRA Company (Kaskelen) | TEPLOSHOP (Astana) | EnKo (Almaty/Astana) |
|---|---|---|---|---|
| Equipment catalogue | Yes (boilers, burners, spare parts) | Yes (283 items) | Yes | Yes |
| Catalogue search | Yes | Yes, by name or part code | Yes | Yes |
| Online cart / checkout | No (enquiry only) | Yes (WooCommerce) | Yes (OpenCart) | Yes |
| Customer account | No | Yes (shop account) | Yes (wishlist, returns) | Yes (registration) |
| Own repair service | Yes (service centre) | No: works done by partner contractors | No service section found | Yes (service department) |
| Online service request form | Yes (name, phone, e-mail, comment, service type) | No (phone, WhatsApp) | Callback request only | No (phone, e-mail) |
| Kazakh-language interface | No (`lang=ru`, no switch) | No | No | No |
| Customer sees repair status | No | No | No | No |
| Messenger channel | WhatsApp, Telegram | WhatsApp | WhatsApp | Instagram, e-mail |

Sources: flame-tech.kz, vectortepla.kz, teploshop.kz, enko.kz (Appendix A).

**B. Off-the-shelf CRM and field-service products (the "buy instead of build" option)**

| Criterion | Bitrix24 [19] | amoCRM / Kommo [21] | Odoo CRM + Planning [20] | Proposed custom system |
|---|---|---|---|---|
| Sales pipeline | Yes | Yes (core strength) | Yes | Yes (F-05) |
| Field visit scheduling and status | Possible through tasks and custom processes; needs configuration | No native field-service module | Yes: field work planning, conflict warnings | Yes, modelled for Alau Term (F-06, F-07) |
| Public catalogue linked to CRM records | Own site builder; existing catalogue must be migrated | No catalogue | Website/e-commerce apps (extra apps) | Yes, reuses the existing RU/KK content |
| Messenger intake | Yes (open channels) | Yes, via third-party connectors | Via add-ons | Out of v1 (manual entry) |
| RU/KK for customers | RU yes; KK quality not verified | RU yes; KK not verified | RU yes; KK not verified | Designed for both (F-09) |
| Cost model | Subscription plans | Per-user subscription | One app free; multi-app plans priced per user | Hosting only; development effort by the team |
| Data control / lock-in | Vendor cloud | Vendor cloud | Cloud or self-hosted | Full control |
| Own engineering contribution (capstone requirement) | Configuration only | Configuration only | Configuration and modules | Data model, state machine, access control, integration |

**C. Gap and conclusion.** None of the four reviewed suppliers offers a Kazakh interface, a service request that the customer can follow, or a visible path from a web request to a field visit. Off-the-shelf CRMs cover the sales pipeline well, and Odoo also covers field scheduling. However, each would need configuration, a recurring per-user cost, migration of the existing bilingual catalogue and an integration layer to the public site, and none of them alone gives a capstone-level own engineering result.

The team therefore builds a focused custom system. It reuses a mature framework (Django) and borrows proven concepts from these products: pipeline stages, conflict warnings and activity history. A small company could rationally choose Bitrix24 or Odoo, so a configured off-the-shelf CRM is kept as baseline **B2** (Section 4.1). Uniqueness on the market is not claimed.

---

## 4. Baselines and technology justification

### 4.1 Baselines

| ID | Baseline | What is compared | Data status |
|---|---|---|---|
| B0 | Current Alau Term process (phone/WhatsApp/e-mail plus static site) | Time from request to technician assignment; share of requests with a named owner; number of lost or duplicate requests | **Not measured**. ALAU-3 collects anonymised counts; if the company cannot provide them, B0 is reported as "not measured" and only B1/B2 are used |
| B1 | Existing static snapshot (`prototype/snapshot/`) | Share of submitted requests that are stored and visible to staff (currently 0%); RU/KK parity of form fields | Measurable now |
| B2 | Configured off-the-shelf CRM (Odoo free single app or Bitrix24 free plan) | Steps and time for the same 3 manager scenarios (create case, assign technician, record visit result) | Planned for PA4 if a trial account is available; otherwise argued qualitatively from Section 3.4 |

### 4.2 Technology choice (weighted criteria)

Scores from 1 (poor) to 5 (strong) are the team's judgement based on official documentation [17], [18], [14]. Weights reflect the requirements in Section 5.

| Criterion | Weight | Django + PostgreSQL (server-rendered) | FastAPI + React + PostgreSQL | Express + React + MongoDB |
|---|---|---|---|---|
| Built-in authentication and permissions (roles, object access) | 20 | 5 | 3 | 2 |
| Ready admin interface for catalogue and users | 15 | 5 | 2 | 1 |
| RU/KK internationalisation support | 15 | 5 | 3 | 3 |
| Relational integrity and transactions (leads, cases, visits, history) | 15 | 5 | 5 | 2 |
| Team experience and learning curve within 10 weeks | 15 | 3 | 3 | 4 |
| Secure defaults (CSRF, XSS escaping, password hashing) | 10 | 5 | 3 | 3 |
| Deployment simplicity (one service plus DB, Docker) | 10 | 4 | 3 | 3 |
| **Weighted score (out of 100)** | 100 | **92** | **63** | **50** |

**Decision:** Django with server-rendered templates and PostgreSQL, using PostgreSQL full-text search for the catalogue [18]. The decision is reversible at PA2 if the team-experience score changes. React would add an API layer and client state without a requirement that needs it, and MongoDB weakens the relational checks the CRM history depends on.

---

## 5. Scope

### 5.1 MVP for the 10-week course (≈ 150 h per student, ≈ 300 h team)

| Priority | Included items (requirement IDs from the October draft) |
|---|---|
| **Must** | F-01 catalogue and search; F-03 sales enquiry; F-04 repair request; F-05 sales pipeline; F-06 technician assignment with conflict check; F-07 visit status with timestamped history; F-08 admin roles; N-01 role access, validation and CSRF; N-02 no secrets or real data in Git; N-05 persistent traceable records |
| **Should** | F-02 and F-09 RU/KK for the core journeys; F-10 staff notification (mail failure must not lose the request); N-03 accessibility of the main journeys; N-04 responsive layout at 360 px |
| **Could** | CRM reports (overdue visits, conversion by stage); N-06 load test; migration of the full snapshot catalogue (all 1,234 pages) |
| **Won't (this course)** | Online payment; 1C/ERP integration; automatic route optimisation; technician mobile app; photo-based diagnosis; payroll |

### 5.2 Assumptions and constraints

- Two students and 10 weeks; the Must items are sized to fit by MTR (week 5) and PA3 (week 6).
- Only fictional demonstration data is used; no real customer names, phones or addresses go into Git (N-02).
- In v1, managers enter visit events reported by technicians; a technician login is a Should, pending ALAU-2.
- Sales and repair stages are provisional until Alau Term confirms them (ALAU-1).
- Deployment is a Docker-based staging environment; production hosting for the company is outside the course.

### 5.3 Why this is more than CRUD

The guidelines (§4.1.3) exclude projects that are only CRUD. The engineering contribution is:
(1) a status state machine for leads and work orders with allowed transitions and an append-only audit trail (actor, event time, entry time);
(2) technician assignment with time-slot conflict detection;
(3) object-level role-based access between public users, managers, technicians and administrators;
(4) a bilingual content model with RU/KK parity checks;
(5) idempotent form submission that prevents duplicate requests;
(6) failure-safe notifications.

---

## 6. Success criteria

| ID | Criterion | Target | Method | ISO/IEC 25010 characteristic [16] | When |
|---|---|---|---|---|---|
| SC-1 | Must requirements pass acceptance tests | 100% of Must acceptance tests pass in CI | Automated tests (pytest/Django test runner) | Functional suitability | PA3 |
| SC-2 | End-to-end traceability | A repair request goes web form → CRM case → technician assignment → visit events → closed, with complete history | Scripted end-to-end test and live demo | Functional suitability | MTR/PA3 |
| SC-3 | Request persistence vs B1 | 100% of valid submissions stored (B1: 0%) | Test with ≥ 20 scripted submissions in RU and KK | Reliability | PA3 |
| SC-4 | Usability | ≥ 5 participants; task completion ≥ 80% on 3 core tasks; mean SUS ≥ 68 [10], [11] | Moderated tests with task time and error log | Interaction capability | PA4 |
| SC-5 | Security | 0 high/critical findings in selected OWASP ASVS Level 1 checks [14] and in the dependency scan; CRM denied to anonymous and wrong-role users on 100% of tested URLs | ASVS checklist, automated access tests, dependency scanner in CI | Security | PA4 |
| SC-6 | Accessibility | 0 failures of selected WCAG 2.2 AA criteria [13] (labels, keyboard, contrast, error identification) on core screens | Automated checker plus manual keyboard pass | Interaction capability | PA4 |
| SC-7 | Bilingual parity | 100% of core-journey strings present in RU and KK; reviewed by a Kazakh speaker | Translation coverage report plus review | Interaction capability | PA4 |
| SC-8 | Performance (Could) | p95 response < 2 s at 50 virtual users | Load test with recorded environment | Performance efficiency | PA4 |
| SC-9 | Comparison with B0/B2 | Report the difference in time-to-assign (B0) and manager steps (B2) where data exists; otherwise state "not measured" | Section 4.1 | — | PA4 |

---

## 7. Team responsibilities and project control

The table reflects the YouTrack project ALAU as checked on 17 December 2026. Account `admin` is Galym Gapar; account `ramazannurlan4` is Nurlan Ramazan.

| Issue | Summary | Assignee | State (17 Dec 2026) | Second student's part |
|---|---|---|---|---|
| ALAU-1 | Record the topic and scope agreement with Alau Term | Gapar | To do | — |
| ALAU-2 | Interview on the current request and visit process | Gapar | To do | Ramazan prepares interface questions |
| ALAU-3 | Collect baseline figures of current work (B0) | Gapar | To do | — |
| ALAU-4 | Check the English document against the pre-defence requirements | Ramazan (UX, analogues, sources) | To do | Gapar checks requirements and architecture |
| ALAU-5 | Obtain and process supervisor comments | Gapar | To do | Each fixes comments on own part |
| ALAU-6 | Prepare materials for the 20 October checkpoint | Ramazan | To do | Gapar checks code and YouTrack links |
| ALAU-7 | Link YouTrack, GitHub and README | Gapar | **Done** | — |
| ALAU-8 | Check the repository package and tag the version | Ramazan | To do | Gapar confirms code version and sets the tag |
| ALAU-9 | Design CRM data and roles | Gapar | To do | — |
| ALAU-10 | Implement public site requests | Ramazan (forms, user journey) | To do | Gapar: server validation and storage |
| ALAU-11 | Implement sales queue and stages | Gapar | To do | Ramazan reviews UI |
| ALAU-12 | Implement repair visits in CRM | Gapar | To do | Ramazan reviews scenario and UI |
| ALAU-13 | RU/KK interface and content management | Ramazan | To do | Gapar: server-side permissions |
| ALAU-14 | Usability, accessibility and quality checks | Ramazan | To do | Gapar: server tests |
| ALAU-15 | Working demo and setup guide | Ramazan (guide, test data, demo script) | To do | Gapar: build and server integration |

**Responsibility for PA1.** In line with ALAU-4 and ALAU-6, Nurlan Ramazan prepared the related-work part: the literature evidence matrix, the competitor and CRM comparison (Section 3) and the assembly of this report. In line with ALAU-1 to ALAU-3 and ALAU-4, Galym Gapar is responsible for the customer evidence (Sections 2.2–2.3, baseline B0) and for checking the requirements, technology choice and scope (Sections 4–5). Customer-related items stay open until ALAU-1 to ALAU-3 are closed.

**Project control.** Each change goes through a feature branch and a pull request reviewed by the other student. Tags mark the assessed versions (`capstone-start`, `pa1`). The YouTrack issues created in October describe the pre-defence. The course milestones PA2–ETR will be added as new issues linked to these branches.

---

## 8. Changes since the 20 October pre-defence

- Reference [1] was cited in October as "Bauer et al."; the DOI 10.1016/j.procir.2020.05.246 belongs to **Mourtzis, Angelopoulos and Panopoulos**. Corrected here.
- All "Unconfirmed" competitor cells were checked again and closed (Section 3.4 A).
- Off-the-shelf CRM and field-service products were added (Section 3.4 B), with an explicit buy-versus-build argument.
- A documented search protocol and an evidence matrix replace the earlier source list; consumer e-commerce studies were replaced by CRM, B2B service and field-service studies.
- Baselines B0–B2 and weighted technology criteria were added; the scope is prioritised for 10 weeks; success criteria are measurable.

## 9. Open items

| Item | Owner | Due |
|---|---|---|
| Dated confirmation of sales/repair stages and roles with Alau Term (ALAU-1) | Gapo-7 | Before PA2 |
| Interview with a manager and, if possible, a technician; B0 counts (ALAU-2, ALAU-3) | Gapo-7, questions by Tenma24 | Before PA2 |
| Supervisor comments on this report (ALAU-5) | Both | Before PA2 |
| Create tags `capstone-start` and `pa1` | Both | On submission |

---

## References

[1] D. Mourtzis, J. Angelopoulos, and N. Panopoulos, "A survey of digital B2B platforms and marketplaces for purchasing industrial product service systems: A conceptual framework," *Procedia CIRP*, vol. 97, pp. 331–336, 2021, doi: 10.1016/j.procir.2020.05.246.

[2] M. Heikinheimo, P. Hautamäki, S. Julkunen, and J. P. Koponen, "B2B service sales on a digital multi-sided platform: Transformation from value chains to value networks," *Industrial Marketing Management*, vol. 116, pp. 26–39, 2024, doi: 10.1016/j.indmarman.2023.11.006.

[3] M. A. Sellitto, "The after-sales strategy of an industrial equipment manufacturer: evaluation and control," *International Journal of Quality & Reliability Management*, vol. 38, no. 7, pp. 1593–1613, 2021, doi: 10.1108/IJQRM-11-2019-0339.

[4] M. Pohludka and H. Štverková, "The best practice of CRM implementation for small- and medium-sized enterprises," *Administrative Sciences*, vol. 9, no. 1, Art. no. 22, 2019, doi: 10.3390/admsci9010022.

[5] O. S. Itani, A. Kalra, and J. Riley, "Complementary effects of CRM and social media on customer co-creation and sales performance in B2B firms: The role of salesperson self-determination needs," *Information & Management*, vol. 59, no. 3, Art. no. 103621, 2022, doi: 10.1016/j.im.2022.103621.

[6] H. Qiu, J. Wang, D. Wang, and Y. Yin, "Service-oriented multi-skilled technician routing and scheduling problem for medical equipment maintenance with sudden breakdown," *Advanced Engineering Informatics*, vol. 57, Art. no. 102090, 2023, doi: 10.1016/j.aei.2023.102090.

[7] V. F. Yu, Y.-S. Lin, P. Jodiawan, S.-W. Lin, and Y.-C. Lai, "The field technician scheduling problem with experience-dependent service times," *Mathematics*, vol. 11, no. 21, Art. no. 4562, 2023, doi: 10.3390/math11214562.

[8] M. Manenzhe, A. Telukdarie, and M. Munsamy, "Maintenance work management process model: incorporating system dynamics and 4IR technologies," *Journal of Quality in Maintenance Engineering*, vol. 29, no. 5, pp. 88–119, 2023, doi: 10.1108/JQME-10-2022-0063.

[9] S. Kergroach, "Giving momentum to SME digitalization," *Journal of the International Council for Small Business*, vol. 1, no. 1, pp. 28–31, 2020, doi: 10.1080/26437015.2020.1714358.

[10] J. R. Lewis, "The System Usability Scale: Past, present, and future," *International Journal of Human–Computer Interaction*, vol. 34, no. 7, pp. 577–590, 2018, doi: 10.1080/10447318.2018.1455307.

[11] A. Bangor, P. T. Kortum, and J. T. Miller, "An empirical evaluation of the System Usability Scale," *International Journal of Human–Computer Interaction*, vol. 24, no. 6, pp. 574–594, 2008, doi: 10.1080/10447310802205776.

[12] V. Bercaru and N. Popescu, "A systematic review of accessibility techniques for online platforms: Current trends and challenges," *Applied Sciences*, vol. 14, no. 22, Art. no. 10337, 2024, doi: 10.3390/app142210337.

[13] W3C, "Web Content Accessibility Guidelines (WCAG) 2.2," W3C Recommendation. [Online]. Available: https://www.w3.org/TR/WCAG22/

[14] OWASP Foundation, "Application Security Verification Standard (ASVS)." [Online]. Available: https://owasp.org/www-project-application-security-verification-standard/

[15] *Systems and software engineering — Life cycle processes — Requirements engineering*, ISO/IEC/IEEE 29148:2018.

[16] *Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Product quality model*, ISO/IEC 25010:2023.

[17] Django Software Foundation, "Internationalization and localization," Django 5.2 documentation. [Online]. Available: https://docs.djangoproject.com/en/5.2/topics/i18n/

[18] PostgreSQL Global Development Group, "Full Text Search," PostgreSQL documentation. [Online]. Available: https://www.postgresql.org/docs/current/textsearch.html

[19] Bitrix24, "Plans and pricing." [Online]. Available: https://www.bitrix24.com/prices/ (accessed Dec. 17, 2026).

[20] Odoo S.A., "Odoo Planning" and "Pricing." [Online]. Available: https://www.odoo.com/app/planning ; https://www.odoo.com/pricing (accessed Dec. 17, 2026).

[21] amoCRM / Kommo, official product site. [Online]. Available: https://www.amocrm.ru/ ; https://www.kommo.com/ (accessed Dec. 17, 2026).

## Appendix A. Reviewed supplier websites (accessed 17 December 2026)

Flame Tech — https://flame-tech.kz/ (also /shop, /services) · EKSTRA Company — https://vectortepla.kz/katalog/ and services page · TEPLOSHOP — https://teploshop.kz/ · EnKo — https://enko.kz/ and https://enko.kz/service · Alau Term snapshot — https://gapo-7.github.io/DIPLOMA/ru/

## AI Statement

**Tool:** Claude (Anthropic), model Claude Opus 5.5, used through the Claude desktop application, on 17 December 2026.
**Purpose and stage:** (1) running literature queries against Crossref/OpenAlex and extracting abstracts; (2) checking the public pages of competitor websites; (3) drafting the structure and English text of this report.
**Not used for:** inventing data. Customer workflow facts are marked *assumed* until confirmed by Alau Term, and baseline values are marked *not measured*.
**Verification by the team (by responsibility area):**
- *Nurlan Ramazan (ALAU-4, ALAU-6: UX, analogues, sources):* checks that every DOI [1]–[12] resolves and matches the cited claim; re-opens the competitor pages in Table 3.4 A and the CRM product pages [19]–[21]; edits the wording of Sections 3 and 6.
- *Galym Gapar (ALAU-4: requirements and architecture; ALAU-1–3: customer evidence):* checks the problem statement and stakeholders against what Alau Term confirms; checks the technology scores (Section 4.2), scope (Section 5) and references [13]–[18].
- Both students confirm these checks by reviewing and approving the pull request that adds this report to the repository. Anything AI-drafted that a student cannot explain is removed before submission.
**Key prompts:** stored in `docs/ai-log.md` in the repository.
