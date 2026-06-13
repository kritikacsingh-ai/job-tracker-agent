import os
import json
import requests
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import anthropic

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_API_KEY = os.getenv("ADZUNA_API_KEY")
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

with open("my-cv.md", "r") as f:
    MY_CV = f.read()

SEEN_JOBS_FILE = "seen_jobs.json"

def load_seen_jobs():
    if os.path.exists(SEEN_JOBS_FILE):
        with open(SEEN_JOBS_FILE, "r") as f:
            return json.load(f)
    return []

def save_seen_jobs(seen_jobs):
    with open(SEEN_JOBS_FILE, "w") as f:
        json.dump(seen_jobs, f)

def fetch_jobs():
    url = "https://api.adzuna.com/v1/api/jobs/gb/search/1"
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_API_KEY,
        "what": "UX designer OR product designer",
        "results_per_page": 10,
        "sort_by": "date"
    }
    response = requests.get(url, params=params)
    return response.json().get("results", [])

def score_job(job_title, job_description, company):
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    
    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1000,
        messages=[
            {
                "role": "user",
                "content": f"""You are a job application assistant for a Senior UX Designer.

Here is the candidate's CV:
{MY_CV}

Here is a job posting:
Company: {company}
Role: {job_title}
Description: {job_description}

Score this job 1-10 on:
- Skills match
- Seniority fit
- Overall fit
- Location fit (candidate is based in Dublin, Ireland and only 
  wants roles in Ireland or mainland Europe. Remote roles are 
  acceptable. UK-only or US-only roles score 0 on location fit.)

If the role is UK-only or US-only with no remote option, set 
the overall score to 0 regardless of other scores.

Then write:
- 2 sentences on why they are a strong fit
- 1 sentence on the key gap
- 2 sentences on the strongest cover letter angle
- 1 sentence on location situation

Keep it concise. Format as JSON like this:
{{
  "score": 8,
  "skills_match": 8,
  "seniority_fit": 7,
  "location_fit": 9,
  "strong_fit": "reason here",
  "key_gap": "gap here",
  "cover_letter_angle": "angle here",
  "location_note": "location situation here"
}}"""
            }
        ]
    )
    
    response_text = message.content[0].text
    clean = response_text.strip().replace("```json", "").replace("```", "")
    return json.loads(clean)

def send_email(job_title, company, score_data, job_url):
    msg = MIMEMultipart()
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = GMAIL_ADDRESS
    msg["Subject"] = f"🎯 New match: {job_title} at {company} ({score_data['score']}/10)"

    body = f"""
New job match found!

Role: {job_title}
Company: {company}
Match score: {score_data['score']}/10

Why you're a strong fit:
{score_data['strong_fit']}

Key gap:
{score_data['key_gap']}

Cover letter angle:
{score_data['cover_letter_angle']}

Location:
{score_data['location_note']}

Apply here: {job_url}
    """

    msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        server.send_message(msg)

def run():
    print("Checking for new jobs...")
    seen_jobs = load_seen_jobs()
    jobs = fetch_jobs()
    print(f"Jobs fetched: {len(jobs)}")
    new_jobs_found = 0

    for job in jobs:
        job_id = job.get("id")
        job_title = job.get("title", "Unknown Role")
        company = job.get("company", {}).get("display_name", "Unknown Company")

        print(f"Checking: {job_title} at {company}")

        if job_id in seen_jobs:
            print("Already seen, skipping.")
            continue

        description = job.get("description", "")
        job_url = job.get("redirect_url", "")

        score_data = score_job(job_title, description, company)
        print(f"Score: {score_data['score']}/10")

        if score_data["score"] >= 7:
            send_email(job_title, company, score_data, job_url)
            print(f"Email sent!")

        seen_jobs.append(job_id)
        new_jobs_found += 1

    save_seen_jobs(seen_jobs)
    print(f"Done. {new_jobs_found} new jobs processed.")

run()
