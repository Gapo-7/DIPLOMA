# PA1 — Problem Definition and Related Work

**Project:** Alau Term website and CRM for heating equipment sales and repair visits. **Team:** Galym Gapar Azamatuly (Gapo-7, SE-2418), Nurlan Ramazan (Tenma24, SE-2431). **Supervisor:** A. B. Kydyrbekova. **Repository:** github.com/Gapo-7/DIPLOMA. **YouTrack:** gapar1.youtrack.cloud/projects/ALAU. **Date:** 17 December 2026.

## 1. Problem and Objectives

**Starting point.** At the start of the course we had a static copy of the Alau Term website (1,234 of its 2,252 pages, in Russian and Kazakh) and our pre-defence documents. The forms on the copied pages do not send anything, and no application code exists yet. Everything below is work done for this course.

**The company.** Alau Term is based in Almaty. It sells boilers, burners, automation and spare parts. Its engineers travel from Almaty to other regions to clean, repair and adjust equipment.

**The problem.** A customer who needs a part or a repair cannot send a request online and later check what happened to it. The current site cannot save a request at all. We checked four competitors: none of them has a Kazakh version of the site, and none shows the customer the status of a repair.

Inside the company, the request, the responsible manager, the technician and the result of the visit are probably kept in different places: phone calls, WhatsApp chats and e-mail. If that is true, requests can get lost, a moved visit leaves no record, and nobody sees which visits are late. We have not confirmed this with the staff yet. Galym is doing that in YouTrack tasks ALAU-1 and ALAU-2, and until then we treat it as an assumption.

This is a software problem for four reasons. The public catalogue and the internal work have to share the same data. Every status change has to be recorded. A technician must not be booked for two visits at the same time. Each role should see only the data it needs.

**Users:** customers (companies that run boiler rooms, building owners), sales and service managers, field technicians, the administrator.

**Goal.** By week 10, deliver a working website in Russian and Kazakh connected to a CRM, where every sales or repair request can be followed from the form to the closed case.

| ID | Objective | How we will measure it | Due |
|---|---|---|---|
| O1 | Confirm the real workflow with Alau Term and write the requirements | Dated meeting notes; at least 10 functional requirements, each with a test | Week 3 (PA2) |
| O2 | Catalogue search and sales/repair forms that save requests | Every valid test request is saved and gets a number; invalid ones are rejected | Week 6 (PA3) |
| O3 | CRM with sales stages and repair visits | Each status change records who made it and when; double booking is blocked; users without the right role are denied | Week 6 (PA3) |
| O4 | Main pages and forms in Russian and Kazakh | Every text in the main pages exists in both languages and is checked by a Kazakh speaker | Week 7 |
| O5 | Evaluate the system | Test report with the results for SC1–SC6 (Section 3) | Week 8 (PA4) |

## 2. Literature and Existing Solutions

**How we searched.** On 17 December 2026 we searched Crossref and OpenAlex with 11 queries. The queries covered CRM in small companies, B2B industrial service, scheduling of field technicians, maintenance work management and usability testing. We kept papers from 2018–2026 (plus one 2008 paper on SUS scores) that are peer-reviewed, have a working DOI and are useful for a system of requests and visits. Out of 88 results we kept 10.

| Ref | What the paper found | Limitation | What it means for us |
|---|---|---|---|
| [1] Mourtzis et al. | Buying industrial equipment online involves many people and little trust, and small firms struggle with standard online marketplaces | Conceptual, not tested in practice | Equipment and service are one process; showing the request status builds trust |
| [2] Heikinheimo et al. | Online platforms let service suppliers handle more customers with fewer sales staff | Large companies in Finland | A website helps only if the sales work inside the company changes too |
| [3] Sellitto | In after-sales service, technical support and customer relations work worse than managers think they should | One company, 7 managers | Repair visits must be a main part of the CRM, not an extra |
| [4] Pohludka & Štverková | A CRM helps small firms when it follows a clear sales funnel | Czech firms, descriptive study | First write down Alau Term's own sales stages, then build the screens |
| [5] Itani et al. | A CRM improves B2B sales when it helps salespeople, together with messengers and social media | Survey answers, US firms | The CRM must save managers time; requests from WhatsApp should also go into it |
| [6] Qiu et al.; [7] Yu et al. | Routes and schedules for technicians are calculated with optimisation models | Simulated data | Store "who" and "when" separately; automatic scheduling is not in version 1 |
| [8] Manenzhe et al. | Maintenance work goes wrong mostly because the work process is not clearly defined | Simulation | Define the request statuses and the allowed changes between them first |
| [9] Lewis | SUS is the most used questionnaire for perceived ease of use; 68 is the average score | Measures opinion, not success at tasks | Use SUS together with task completion and time |

**What we take from the papers.**
- A CRM helps only when it follows how the company really works [4], [5], [8]. We will build the list of statuses from Alau Term's real process, not from a generic template.
- In industrial sales, repair and service matter as much as the sale [1]–[3]. That is why repair visits are part of the core system.
- The scheduling papers [6], [7] are built for large service teams. Alau Term has only a few technicians, so a manager assigns visits by hand and the system warns about time clashes. Automatic scheduling can be added later.
- All studies come from the EU, the US, Brazil or China. None of them looked at a Kazakh company or a Russian–Kazakh interface, so we use them as guidance and will check our design with real users.

**Existing solutions.** We looked at the public pages of four Kazakh suppliers and three ready-made CRM products on 17 December 2026. We did not send test requests, so that we would not create fake leads for real companies.

| Feature | Flame Tech | EKSTRA | TEPLOSHOP | EnKo | Bitrix24 / amoCRM | Odoo |
|---|---|---|---|---|---|---|
| Catalogue and search | Yes | Yes | Yes | Yes | No catalogue; Bitrix24 site builder would need the catalogue moved over | Separate website app |
| Own repair service | Yes | No, uses partner firms | Not found | Yes | — | — |
| How to request a repair | Web form | Phone, WhatsApp | Call-back request | Phone, e-mail | Forms, messengers | Forms |
| Kazakh version | No | No | No | No | Not checked | Not checked |
| Customer sees repair status | No | No | No | No | No | No |
| Planning technician visits | Not visible | Not visible | Not visible | Not visible | Bitrix24: tasks that need setup; amoCRM: none | Yes, warns about clashes |
| Cost and hosting | — | — | — | — | Monthly subscription, runs on vendor's servers | Price per user, or own server |

**What is missing.** None of the four suppliers has a Kazakh version, a repair request the customer can follow, or a link from a website request to a technician visit. Ready-made CRMs handle sales stages well, and Odoo can also plan visits. Using one would still mean setting it up, paying for every user, moving the bilingual catalogue and connecting it to the public site, and it would leave no engineering work of our own. So we build our own system on an existing framework, and we will compare it with a set-up Odoo or Bitrix24 (baseline B2).

**Technology.** We scored three options on seven weighted criteria: built-in login and roles (20), admin panel (15), translation support (15), linked data and transactions (15), our experience (15), security defaults (10), deployment (10). Django with PostgreSQL scored 92 out of 100, FastAPI with React 63, Express with MongoDB 50. Django already has roles, an admin panel, Russian/Kazakh translation support and CSRF protection [12]. PostgreSQL keeps related records consistent and supports full-text search for the catalogue [13].

## 3. Scope and Success Criteria

**What we build in 10 weeks (about 300 hours for two people).**
- *Must:* catalogue and search; sales and repair forms; sales stages (New, Contacted, Quoted, Won/Lost); assigning a technician with a time-clash check; visit statuses with a dated history; user roles; input checks and CSRF protection; no passwords or real customer data in Git.
- *Should:* Russian and Kazakh for the main pages; e-mail to the manager (if the e-mail fails, the request is still saved); WCAG 2.2 AA on the main pages; pages that work on a 360 px phone screen.
- *Could:* CRM reports, a load test, moving the full catalogue from the old site.
- *Won't (in this course):* online payment, 1C/ERP integration, automatic routes, a mobile app for technicians.
- *Assumptions:* demo data is made up; in version 1, managers enter what technicians report by phone; Alau Term confirms the sales and repair stages before PA2.

**Why this is more than CRUD.** Statuses can only change in allowed steps, and the history of changes cannot be edited. The system checks for time clashes before a technician is assigned. Access is checked for each record, not only for each page. All texts are stored in two languages. Sending the same form twice does not create two requests.

**Baselines.** B0: how the company works now (time until a technician is assigned, share of requests with a responsible manager); not measured yet, task ALAU-3. B1: the old static site, which saves 0% of requests. B2: Odoo or Bitrix24 set up for the same three manager tasks.

| ID | Criterion | Target | How we check |
|---|---|---|---|
| SC1 | Must features work | All acceptance tests pass in CI | Automated tests |
| SC2 | A request can be followed | Form → CRM case → technician assigned → visit → closed, with full history | End-to-end test and demo |
| SC3 | Requests are saved (B1 saves 0%) | All of at least 20 test requests in Russian and Kazakh are saved | Scripted test |
| SC4 | Easy to use | At least 5 people; at least 80% of tasks completed; average SUS 68 or higher [9], [10] | User test |
| SC5 | Security | No high or critical issues in OWASP ASVS Level 1 checks and the dependency scan [11] | Checklist and scanner |
| SC6 | Accessibility and both languages | No failures on the chosen WCAG 2.2 AA checks; every text exists in both languages | Checker, keyboard test, review |

**Who does what (YouTrack).** Nurlan (ALAU-4, ALAU-6): literature, competitor analysis and this report. Galym (ALAU-1 to ALAU-3): company interviews, requirements and checking the technology choice. We review each other's pull requests.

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
[11] OWASP, "Application Security Verification Standard," https://owasp.org/www-project-application-security-verification-standard/ ; W3C, "WCAG 2.2," https://www.w3.org/TR/WCAG22/
[12] Django documentation, "Internationalization and localization," https://docs.djangoproject.com/en/5.2/topics/i18n/
[13] PostgreSQL documentation, "Full Text Search," https://www.postgresql.org/docs/current/textsearch.html
Websites checked on 17 Dec 2026: flame-tech.kz, vectortepla.kz, teploshop.kz, enko.kz, bitrix24.com/prices, amocrm.ru, odoo.com/app/planning, odoo.com/pricing.
