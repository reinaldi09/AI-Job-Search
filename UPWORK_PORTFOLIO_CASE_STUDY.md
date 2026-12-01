# Upwork Portfolio Case Study — Ready to Copy & Paste

Use the sections below directly inside your **Upwork Portfolio** item (Project Title, Role, Project Description, Skills, and Client Pitch).

---

## 1. Upwork Portfolio Title (Max 70 chars)
`AI Job OS: Multi-Track LinkedIn & Threads Scraper + Auto-CV (n8n & GPT-4o)`

---

## 2. Your Role
`Lead AI Automation & n8n Workflow Engineer`

---

## 3. Upwork Project Description (Copy-Paste Ready)

### Overview
I architected and deployed a fully autonomous, multi-persona **AI Job Hunting & Application OS** powered by **n8n, OpenAI (GPT-4o), Notion API, and Google Workspace (Drive & Docs API)**. The system eliminates 90%+ of manual job hunting and document tailoring effort by automatically scraping, filtering, deduplicating, and generating tailored application emails, cover letters, and formatted Google Docs/PDF CVs across 5 distinct career tracks.

### The Challenge
Job seekers and recruitment teams waste hours daily switching between LinkedIn and social platforms (Threads), filtering out irrelevant or "open to work" noise, manually tracking applications, and rewriting CVs/cover letters for every role without breaking document formatting. Additionally, browser-based scraping puts personal accounts at high risk of suspension.

### The Solution
I engineered a modular **6-workflow n8n architecture** featuring:
1. **Zero-Ban Multi-Platform Scraping:** Combines LinkedIn's Public Guest Jobs API (with throttled `2.5s` batching) and Jina Reader (`r.jina.ai`) for Threads, achieving 100% cookie-free extraction with zero account suspension risk.
2. **Dynamic Notion Control Panel (`Job OS Search Config`):** Instead of hardcoding keywords in n8n, all 5 scraping workflows read live keywords, positive/negative filters, multi-location lists (e.g., `Indonesia, Singapore`), and an automated **Overseas Visa/Relocation filter toggle** directly from a Notion database.
3. **2-Stage Notion CRM (`Job Inbox` → `Applications Tracker`):** Raw openings land in a staging inbox. When a user selects desired deliverables (`Email`, `Cover Letter`, `Tailor CV`) and sets status to `Ready to Generate`, GPT-4o generates executive-grade Markdown documents and migrates the entry into the clean Tracking CRM.
4. **Native Google Docs Auto-CV Generation:** Duplicates track-specific Google Docs CV templates into dedicated Google Drive folders and injects tailored summaries and ATS-ordered skills via the Google Docs `batchUpdate` API — preserving 100% of the original typography and providing a 1-click PDF export link directly inside Notion.
5. **Automated Database Hygiene:** A scheduled midnight cleanup workflow automatically archives skipped and expired (`>7 days`) inbox entries to keep the Notion workspace fast and scalable.

### Key Outcomes & Impact
- **6 production n8n workflows** deployed and running 24/7 with zero manual intervention.
- **~15–25 minutes saved per job application** (automated JD analysis, Email/Cover Letter drafting, and Google Docs/PDF CV creation in under 20 seconds).
- **100% No-Code Management:** Non-technical users can update search keywords, blocklists, and target countries directly from Notion on desktop or mobile.

---

## 4. Recommended Upwork Skills Tags
`n8n` • `OpenAI API` • `AI Agent Development` • `Notion API` • `Google Docs API` • `Workflow Automation` • `Web Scraping` • `Python` • `REST API Integration` • `Prompt Engineering`

---

## 5. Short Pitch Snippet for Upwork Proposals (When Applying to Automation Jobs)
> *"I recently built a 6-workflow autonomous AI system in n8n integrating OpenAI (GPT-4o), Notion REST API, and Google Docs API that scrapes LinkedIn & Threads without login risk, reads dynamic filter configs from Notion, and auto-generates formatted Google Docs/PDF documents in under 20 seconds. You can inspect the full sanitized architecture and n8n workflow JSONs in my GitHub portfolio here: https://github.com/reinaldi09/AI-Job-Search"*
