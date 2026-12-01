# 🤖 AI Job OS — Autonomous Multi-Track Job Hunting, ATS CV Tailoring & Notion CRM (n8n + GPT-4o + Google Docs)

An end-to-end, production-grade **AI Automation & Multi-Persona Career OS** built with **n8n**, **OpenAI (`gpt-4o`)**, **Notion API**, and **Google Workspace (Drive & Docs API)**.

Instead of manually browsing job boards, filtering irrelevant posts, and rewriting CVs and cover letters for every application, this system runs **24/7 on autopilot**: scraping fresh openings from **LinkedIn** and **Threads** without risking account bans, deduplicating them into a Notion staging inbox, letting the user pick which documents to generate via Notion checkboxes, and automatically producing tailored **Application Emails (`.md`)**, **Cover Letters (`.md`)**, and **ATS-optimized Google Docs CVs (with 1-click PDF export)** — all controlled dynamically from a single Notion configuration table.

---

## ✨ Key Engineering Highlights

- **Zero-Login, Zero-Ban Scraping Architecture:**
  - **LinkedIn:** Uses the public LinkedIn Jobs Guest API with throttled batching (`2.5s` intervals) and multi-location support.
  - **Threads (`threads.com`):** Uses Jina Reader (`r.jina.ai`) Markdown extraction + custom regex/NLP seeker-blocklist filtering (eliminating "open to work" noise).
- **Dynamic No-Code Control Panel in Notion (`⚙️ Job OS Search Config`):**
  - Change search keywords, positive/negative filters, and target locations (e.g., `Indonesia, Cikarang, Jabodetabek, Singapore`) directly from Notion — even from mobile — without touching n8n code.
  - **Smart Overseas Visa/Relocation Filter:** Automatically detects non-domestic locations and appends `("relocation" OR "visa sponsorship" OR "visa provided")` to LinkedIn queries when enabled.
- **2-Database Notion Architecture (Clean Staging vs. Active CRM):**
  - `DB Job Inbox (Scraped Jobs)` acts as a staging buffer with `Workflow Status` (`Inbox` → `Ready to Generate` → `Generated & Moved` / `Skip`) and `Generate Docs` multi-select (`Generate Email`, `Generate Cover Letter`, `Tailor CV`).
  - `DB Applications` stays 100% clean, containing only approved applications with Markdown code blocks (1-click copy) and direct Google Docs/PDF CV links.
- **Automated Google Docs CV Tailoring (Preserving 100% Native Layout):**
  - Duplicates native Google Docs Master CV templates into dedicated Google Drive folders per career track.
  - Programmatically replaces `{{PROFESSIONAL_SUMMARY}}`, `{{TECHNICAL_SKILLS}}`, and `{{SPECIALIZED_SKILLS}}` placeholders using the Google Docs `batchUpdate` API while keeping original typography, tables, and margins intact.
- **Multi-Persona / Multi-User Modularity (5 Career Tracks + 1 Maintenance Engine):**
  - Supports 5 distinct career personas across 2 isolated Notion workspaces (Engineering/PM, AI/n8n Freelance, Graphic Design/Tutor, Academic Lecturer, Corporate Management Trainee).
- **Automated Midnight Hygiene (`Daily Auto-Cleanup`):**
  - Scheduled workflow archives `Skip` rows, stale `Inbox` rows (`> 7 days`), and already-migrated rows (`> 3 days`) every night at `00:00` to keep Notion fast and clutter-free.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    CFG[("Notion Control Panel<br/>⚙️ Job OS Search Config<br/>Keywords • Filters • Multi-Location • Visa Toggle")]

    subgraph "1. AUTONOMOUS SCRAPERS (Every 6 Hours)"
        S1["LinkedIn Guest API Scraper<br/>(Throttled Batching + Auto Visa/Relocation Filter)"]
        S2["Threads Public Scraper<br/>(Jina Reader + Seeker Blocklist Filter)"]
    end

    CFG --> S1
    CFG --> S2

    S1 --> INBOX[("Notion Staging DB<br/>📥 DB Job Inbox")]
    S2 --> INBOX

    INBOX -->|"User selects Docs & sets<br/>Status = Ready to Generate"| AI["n8n AI Agent (OpenAI GPT-4o)<br/>Persona-Aware Prompt + Master Knowledge Base"]

    AI --> GDRIVE["Google Drive API<br/>Duplicate Track-Specific Master CV Template"]
    GDRIVE --> GDOCS["Google Docs API (batchUpdate)<br/>Replace {{SUMMARY}} & {{SKILLS}} Placeholders"]

    GDOCS --> TRACK[("Notion Tracking CRM<br/>📊 DB Applications<br/>• Email & Cover Letter (.md blocks)<br/>• Tailored CV Docs + Instant PDF Link")]

    CLEAN["Workflow 06: Daily Auto-Cleanup (00:00)<br/>Archives 'Skip' & Stale (>7d) Inbox Rows"] -.-> INBOX
```

---

## 📂 Repository Structure

```text
AI-Job-Search/
├── README.md
├── UPWORK_PORTFOLIO_CASE_STUDY.md
├── workflows/
│   ├── 01_linkedin_engineering_scraper_and_ai_cv_generator.json
│   ├── 02_threads_ai_freelance_scraper_and_pitch_generator.json
│   ├── 03_threads_creative_design_scraper_and_cv_generator.json
│   ├── 04_linkedin_academic_lecturer_scraper_and_cv_generator.json
│   ├── 05_linkedin_corporate_mt_scraper_and_cv_generator.json
│   └── 06_daily_notion_inbox_auto_cleanup.json
└── scripts/
    └── threads_to_notion.py   # Zero-dependency standalone Python CLI scraper
```

---

## 🚀 Quick Setup Guide

1. **Notion Setup:**
   - Create a Notion Internal Integration at [notion.so/my-integrations](https://www.notion.so/my-integrations) and share your target page with it.
   - Create 3 databases: `DB Job Inbox`, `DB Applications`, and `Job OS Search Config`.
2. **Google Drive & Docs Setup:**
   - Upload your Master CV to Google Drive as a Native Google Doc and insert placeholders (`{{PROFESSIONAL_SUMMARY}}`, `{{TECHNICAL_SKILLS}}`, `{{SPECIALIZED_SKILLS}}`).
3. **n8n Import:**
   - Import any JSON file from `workflows/` into your n8n instance.
   - Replace placeholders (`YOUR_NOTION_INTEGRATION_TOKEN`, `YOUR_NOTION_INBOX_DB_ID`, `YOUR_GOOGLE_DOCS_CV_TEMPLATE_ID`, etc.) and attach your **OpenAI API** and **Google Docs OAuth2** credentials.
   - Activate the workflow!

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Orchestration & Cron** | n8n (Self-Hosted) |
| **AI / LLM** | OpenAI `gpt-4o` (n8n LangChain AI Agent) |
| **CRM & Control Panel** | Notion REST API (`2022-06-28`) |
| **Document Automation** | Google Drive API v3 & Google Docs API (`batchUpdate`) |
| **Data Extraction** | LinkedIn Public Jobs Guest API, Jina Reader (`r.jina.ai`), Python 3 |

---

## 👨‍💻 Author & Portfolio

**Ahmad Reinaldi Akbar** — Automation & AI Workflow Engineer  
- 🌐 Portfolio: [https://reinaldi.gragih.my.id/](https://reinaldi.gragih.my.id/)  
- 💼 LinkedIn: [https://www.linkedin.com/in/ahmad-reinaldi-akbar/](https://www.linkedin.com/in/ahmad-reinaldi-akbar/)  
- 🐙 GitHub: [https://github.com/reinaldi09](https://github.com/reinaldi09)

> *Interested in building a custom n8n AI automation, Notion CRM, or automated document generation pipeline for your business? Feel free to reach out via Upwork or LinkedIn!*
