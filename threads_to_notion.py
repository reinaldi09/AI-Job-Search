#!/usr/bin/env python3
"""
Threads -> Notion Job Hunter
Scrapes public job postings from Threads (threads.com/search), parses company, position,
salary, contact email, and post link, checks for duplicates in Notion DB Applications,
and inserts new job postings automatically.
"""

import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Set

NOTION_INBOX_DATABASE_ID = "YOUR_NOTION_INBOX_DB_ID"
NOTION_TRACKING_DATABASE_ID = "YOUR_NOTION_TRACKING_DB_ID"
NOTION_MASTER_CV_PAGE_ID = "YOUR_NOTION_MASTER_CV_PAGE_ID"
NOTION_DATABASE_ID = NOTION_INBOX_DATABASE_ID
NOTION_VERSION = "2022-06-28"
DEFAULT_TOKEN_PATH = os.path.expanduser("~/.config/notion/token")

DEFAULT_QUERIES = [
    "loker engineering",
    "engineering hiring",
    "loker bumn",
    "Loker Jakarta",
    "loker it",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,id;q=0.8",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-User": "?1",
    "Sec-Fetch-Dest": "document",
    "Upgrade-Insecure-Requests": "1",
}


def get_notion_token() -> str:
    env_token = os.environ.get("NOTION_TOKEN")
    if env_token:
        return env_token.strip()
    if os.path.exists(DEFAULT_TOKEN_PATH):
        with open(DEFAULT_TOKEN_PATH, "r", encoding="utf-8") as f:
            return f.read().strip()
    raise RuntimeError(
        "Notion API token not found. Set NOTION_TOKEN or save it in ~/.config/notion/token"
    )


def fetch_threads_posts(query: str, serp_type: str = "tags") -> List[Dict[str, Any]]:
    """Fetch public Threads posts from SSR JSON or Jina Reader fallback."""
    encoded_q = urllib.parse.quote(query)
    url = f"https://www.threads.com/search?q={encoded_q}&serp_type={serp_type}"
    posts: List[Dict[str, Any]] = []

    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        posts = extract_posts_from_ssr_html(html)
    except urllib.error.HTTPError as e:
        print(f"[WARN] Direct HTTP {e.code} on '{query}', trying Jina Reader fallback...")
    except Exception as e:
        print(f"[WARN] Direct fetch error on '{query}': {e}, trying Jina Reader fallback...")

    if not posts:
        try:
            jina_url = f"https://r.jina.ai/{url}"
            req = urllib.request.Request(
                jina_url,
                headers={"User-Agent": HEADERS["User-Agent"], "Accept": "text/plain"},
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                md = resp.read().decode("utf-8", errors="ignore")
            posts = extract_posts_from_jina_markdown(md)
        except Exception as e:
            print(f"[WARN] Jina fallback failed for '{query}': {e}")

    return posts


def extract_posts_from_ssr_html(html: str) -> List[Dict[str, Any]]:
    scripts = re.findall(r"<script[^>]*data-sjs[^>]*>(.*?)</script>", html, re.S)
    posts: List[Dict[str, Any]] = []
    seen_codes: Set[str] = set()

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            if "caption" in obj and isinstance(obj["caption"], dict) and "code" in obj:
                code = obj.get("code")
                txt = obj["caption"].get("text")
                user = (obj.get("user") or {}).get("username") or "threads_user"
                taken_at = obj.get("taken_at")
                if code and txt and code not in seen_codes:
                    seen_codes.add(code)
                    posts.append(
                        {
                            "code": code,
                            "username": user,
                            "taken_at": taken_at,
                            "text": txt.strip(),
                            "url": f"https://www.threads.com/@{user}/post/{code}",
                        }
                    )
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    for s in scripts:
        if '"caption":' in s:
            try:
                walk(json.loads(s))
            except Exception:
                pass
    return posts


def extract_posts_from_jina_markdown(md: str) -> List[Dict[str, Any]]:
    """Parse posts out of r.jina.ai Markdown snapshot of Threads search."""
    posts: List[Dict[str, Any]] = []
    seen_keys: Set[str] = set()
    blocks = re.split(r"\[!\[Image \d+: [^\]]*profile picture\]\([^)]+\)\]", md)
    for block in blocks[1:]:
        m_user = re.match(r"^\((https://www\.threads\.(?:com|net)/@([A-Za-z0-9_.]+))\)", block.strip())
        if not m_user:
            continue
        profile_url, username = m_user.groups()
        rest = block.strip()[m_user.end():].strip()

        # Check if there is a specific post permalink inside this block
        m_post = re.search(
            r"\((https://www\.threads\.(?:com|net)/@[A-Za-z0-9_.]+/post/([A-Za-z0-9_-]+))\)",
            rest,
        )
        if m_post:
            post_url, code = m_post.groups()
        else:
            code = f"{username}_{abs(hash(rest[:120])) % 1000000}"
            post_url = profile_url

        lines = []
        for line in rest.splitlines():
            s = line.strip()
            if not s or s == "Translate" or re.match(r"^[\d.,]+[KM]?$", s):
                continue
            if re.match(r"^\[[^\]]+\]\(https://www\.threads\.(?:com|net)/", s):
                continue
            if s.startswith("[![Image"):
                break
            lines.append(s)

        text = "\n".join(lines).strip()
        key = f"{username}:{text[:80]}"
        if text and key not in seen_keys:
            seen_keys.add(key)
            posts.append(
                {
                    "code": code,
                    "username": username,
                    "taken_at": int(time.time()),
                    "text": text,
                    "url": post_url,
                }
            )
    return posts


def is_valid_job_post(text: str, filter_keywords: Optional[List[str]] = None) -> bool:
    t = text.lower()
    # Must look like an actual job opening, not someone begging for a job ("info loker dong")
    job_markers = [
        "hiring",
        "lowongan",
        "loker",
        "dibutuhkan",
        "posisi",
        "vacancy",
        "open recruitment",
        "rekrutmen",
        "kualifikasi",
        "persyaratan",
        "requirement",
        "apply",
        "lamaran",
        "cv",
        "gaji",
        "salary",
        "penempatan",
    ]
    if not any(m in t for m in job_markers):
        return False

    # Exclude short "info loker dong" seeker posts
    if len(text.strip()) < 45:
        return False
    seeker_phrases = [
        "info loker dong",
        "info loker we",
        "butuh kerjaan",
        "cari loker",
        "ada info loker",
    ]
    if any(sp in t for sp in seeker_phrases) and len(text.strip()) < 100:
        return False

    if filter_keywords:
        if not any(kw.lower() in t for kw in filter_keywords):
            return False

    return True


def parse_job_details(post: Dict[str, Any]) -> Dict[str, Any]:
    text = post["text"]
    username = post["username"]

    # 1. Extract Position
    position = None
    pos_patterns = [
        r"(?:posisi|position|role|jabatan|lowongan|hiring)\s*[:\-–]\s*([^\n•💰📍]{3,70})",
        r"(?:we're hiring!|we are hiring!?|open recruitment!?)\s*\n+([^\n•💰📍]{4,70})",
        r"(?:dibutuhkan)\s+([A-Z][A-Za-z0-9 /&\-()]{3,55})",
    ]
    for pat in pos_patterns:
        m = re.search(pat, text, re.I)
        if m:
            candidate = m.group(1).strip(" :-–•*⚡")
            if len(candidate) >= 3:
                position = candidate
                break

    if not position:
        # Fallback: first meaningful line
        first_line = text.splitlines()[0].strip()
        position = first_line[:65] if len(first_line) > 3 else "Job Opening (Threads)"

    # 2. Extract Company
    company = None
    # Check if position has " - Company" (e.g., "PMO - GoTo" or "Admin External – Danone")
    if " - " in position or " – " in position:
        parts = re.split(r"\s+[\-–]\s+", position, maxsplit=1)
        if len(parts) == 2 and len(parts[1]) <= 40:
            position, company = parts[0].strip(), parts[1].strip()

    if not company:
        comp_patterns = [
            r"(?:company|perusahaan|pt\.?|cv\.?)\s*[:\-–]?\s*(PT\.?\s+[A-Za-z0-9 .,&()\-]{3,45})",
            r"\b(PT\.?\s+[A-Z][A-Za-z0-9 .,&()\-]{2,40})",
            r"(?:di|at)\s+(PT\.?\s+[A-Za-z0-9 .,&()\-]{3,40})",
        ]
        for pat in comp_patterns:
            m = re.search(pat, text)
            if m:
                company = m.group(1).strip(" .,:-–\n")
                break

    if not company:
        company = f"Threads @{username}"

    # 3. Extract Location if present and append to Company like user's existing convention ("Shopee, JKT")
    loc_match = re.search(
        r"(?:lokasi|area|penempatan|location)\s*[:\-–]\s*([^\n💰🎁📌]{3,35})",
        text,
        re.I,
    )
    if loc_match and "," not in company:
        loc = loc_match.group(1).strip()
        if len(loc) <= 25:
            company = f"{company} ({loc})"

    # 4. Extract Salary (number) & Currency
    salary_num: Optional[int] = None
    currency = "IDR"
    if "sgd" in text.lower() or "s$" in text.lower():
        currency = "SGD"
    elif "usd" in text.lower() or "us$" in text.lower():
        currency = "USD"

    # Match "Rp 6.000.000" or "5 JT" or "6.300.000"
    jt_match = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:jt|juta)\b", text, re.I)
    rp_match = re.search(r"(?:rp\.?\s*)?(\d{1,2}(?:\.\d{3}){2})\b", text, re.I)
    if rp_match:
        digits = rp_match.group(1).replace(".", "")
        if digits.isdigit():
            salary_num = int(digits)
    elif jt_match:
        val = float(jt_match.group(1).replace(",", "."))
        salary_num = int(val * 1_000_000)

    # 5. Extract Email Contact
    email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)
    email = email_match.group(0) if email_match else None

    # 6. Timestamp to YYYY-MM-DD
    ts = post.get("taken_at")
    if isinstance(ts, (int, float)) and ts > 1_000_000_000:
        dt_str = datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc).strftime(
            "%Y-%m-%d"
        )
    else:
        dt_str = datetime.date.today().isoformat()

    return {
        "company": company[:90],
        "position": position[:90],
        "salary": salary_num,
        "currency": currency,
        "email": email,
        "date": dt_str,
        "url": post["url"],
        "username": username,
        "raw_text": text,
    }


def get_existing_notion_urls(token: str) -> Set[str]:
    """Fetch existing URLs in DB Job Inbox and DB Applications to prevent duplicates."""
    existing: Set[str] = set()
    for db_id in (NOTION_INBOX_DATABASE_ID, NOTION_TRACKING_DATABASE_ID):
        url = f"https://api.notion.com/v1/databases/{db_id}/query"
        req = urllib.request.Request(
            url,
            data=json.dumps({"page_size": 100}).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Notion-Version": NOTION_VERSION,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for row in data.get("results", []):
                props = row.get("properties", {})
                for u_key in ("Source Link", "Reference Link", "Website for tracking progress"):
                    u_val = (props.get(u_key) or {}).get("url")
                    if u_val:
                        existing.add(u_val)
                for t_key in ("Company / Source", "Company"):
                    t_arr = (props.get(t_key) or {}).get("title") or []
                    if t_arr:
                        existing.add(t_arr[0].get("plain_text", ""))
        except Exception:
            pass
    return existing


def insert_job_to_notion(token: str, job: Dict[str, Any]) -> Dict[str, Any]:
    """Insert a parsed Threads job posting into Notion DB Job Inbox (Scraped Jobs)."""
    properties: Dict[str, Any] = {
        "Company / Source": {"title": [{"text": {"content": job["company"]}}]},
        "Position": {"rich_text": [{"text": {"content": job["position"]}}]},
        "Workflow Status": {"select": {"name": "Inbox"}},
        "Generate Docs": {
            "multi_select": [
                {"name": "Generate Email"},
                {"name": "Generate Cover Letter"},
                {"name": "Tailor CV"},
            ]
        },
        "Move to Tracking": {"checkbox": True},
        "Scraped Date": {"date": {"start": job["date"]}},
        "Source Link": {"url": job["url"]},
        "Raw Job Description": {"rich_text": [{"text": {"content": job["raw_text"][:1900]}}]},
    }
    if job.get("email"):
        properties["Contact Email"] = {"email": job["email"]}

    children = [
        {
            "object": "block",
            "type": "heading_3",
            "heading_3": {
                "rich_text": [{"type": "text", "text": {"content": "Threads Job Post Content"}}]
            },
        },
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {"content": job["raw_text"][:1900]},
                    }
                ]
            },
        },
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [
                    {
                        "type": "text",
                        "text": {
                            "content": f"Source: {job['url']}",
                            "link": {"url": job["url"]},
                        },
                    }
                ]
            },
        },
    ]

    payload = {
        "parent": {"database_id": NOTION_DATABASE_ID},
        "properties": properties,
        "children": children,
    }

    req = urllib.request.Request(
        "https://api.notion.com/v1/pages",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Notion-Version": NOTION_VERSION,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Threads to Notion Job Hunter")
    parser.add_argument(
        "--queries",
        nargs="+",
        default=DEFAULT_QUERIES,
        help="Threads search queries to run",
    )
    parser.add_argument(
        "--filter",
        nargs="*",
        default=None,
        help="Optional keywords to filter job posts",
    )
    parser.add_argument(
        "--max-insert",
        type=int,
        default=3,
        help="Maximum new jobs to insert into Notion per run",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print parsed jobs without inserting into Notion",
    )
    args = parser.parse_args()

    token = get_notion_token()
    existing_urls = get_existing_notion_urls(token)
    print(f"[INFO] Loaded {len(existing_urls)} existing URLs/titles from Notion DB Applications.")

    all_jobs: List[Dict[str, Any]] = []
    seen_post_urls: Set[str] = set()

    for idx, q in enumerate(args.queries):
        if idx > 0:
            time.sleep(2.5)
        serp_type = "default" if q.lower() in ("loker bumn", "loker it", "loker jakarta") else "tags"
        print(f"[INFO] Searching Threads for: '{q}' (serp_type={serp_type})...")
        posts = fetch_threads_posts(q, serp_type=serp_type)
        print(f"       Found {len(posts)} raw posts.")
        for p in posts:
            if p["url"] in seen_post_urls:
                continue
            seen_post_urls.add(p["url"])
            if is_valid_job_post(p["text"], args.filter):
                job = parse_job_details(p)
                all_jobs.append(job)

    print(f"[INFO] Total valid job posts extracted: {len(all_jobs)}")

    inserted = 0
    for job in all_jobs:
        if job["url"] in existing_urls or job["company"] in existing_urls:
            print(f"[SKIP] Duplicate already in Notion: {job['company']} ({job['url']})")
            continue

        print(
            f"[JOB] Company: {job['company']} | Position: {job['position']} | "
            f"Salary: {job['salary']} {job['currency']} | URL: {job['url']}"
        )

        if args.dry_run:
            continue

        try:
            res = insert_job_to_notion(token, job)
            print(f"  -> [SUCCESS] Inserted into Notion! Page ID: {res.get('id')}")
            existing_urls.add(job["url"])
            inserted += 1
            if inserted >= args.max_insert:
                print(f"[INFO] Reached --max-insert limit ({args.max_insert}). Stopping.")
                break
        except Exception as e:
            print(f"  -> [ERROR] Failed to insert into Notion: {e}", file=sys.stderr)

    print(f"[DONE] Inserted {inserted} new job(s) into Notion DB Applications.")


if __name__ == "__main__":
    main()
