import requests
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import argparse
import os
import sys
import datetime
from dotenv import load_dotenv

load_dotenv()

def fetch_jobs_from_api(role, rapidapi_key):
    # JSearch API endpoint
    url = "https://jsearch.p.rapidapi.com/search"
    
    # We specify India, and ask for jobs with experience requirements matching freshers
    # JSearch allows searching by query
    query_str = f"{role} under 2 years experience in India"
    
    querystring = {
        "query": query_str,
        "page": "1",
        "num_pages": "1",
        "date_posted": "today" # Last 24 hours
    }

    headers = {
        "x-rapidapi-key": rapidapi_key,
        "x-rapidapi-host": "jsearch.p.rapidapi.com"
    }
    
    print(f"Fetching jobs from RapidAPI for: {role}")

    try:
        response = requests.get(url, headers=headers, params=querystring)
        response.raise_for_status()
        data = response.json()
        
        job_results = []
        
        # JSearch returns jobs in the 'data' array
        for job in data.get('data', []):
            title = job.get('job_title', 'Unknown')
            company = job.get('employer_name', 'Unknown')
            link = job.get('job_apply_link') or job.get('job_google_link') or 'Unknown'
            # Format date from UTC string or use fallback if missing
            posted_date_str = job.get('job_posted_at_datetime_utc', 'Unknown Date')
            
            # API might provide min/max required experience in months
            exp_info = "Not specified"
            req_exp = job.get('job_required_experience')
            if req_exp:
                months_exp = req_exp.get('required_experience_in_months')
                if months_exp is not None:
                    years = months_exp / 12
                    exp_info = f"{years:.1f} years"
            
            # Since the API search string included "under 2 years experience", 
            # we consider these matches. Let's do a strict secondary check if they supplied strictly > 2 years.
            if req_exp and req_exp.get('required_experience_in_months') is not None:
                if req_exp.get('required_experience_in_months') > 24:
                     continue # Skip if explicitly requires more than 2 years
                     
            skills = ", ".join(job.get('job_required_skills', []) or [])
            if not skills:
                skills = "See description for skills"

            job_results.append({
                'title': title,
                'company': company,
                'experience': exp_info,
                'skills': skills[:200] + "..." if len(skills) > 200 else skills,
                'link': link,
                'posted': posted_date_str
            })
            
        return job_results

    except Exception as e:
        print(f"Failed to fetch jobs for {role} from API: {e}")
        return []

def send_email(target_email, email_password, job_results, roles):
    if not job_results:
        print("No new jobs found matching the criteria in the last 24 hours. Email will not be sent.")
        return
        
    sender_email = target_email
    recipient_email = target_email
    
    # Create message
    msg = MIMEMultipart("alternative")
    date_str = datetime.datetime.now().strftime("%Y-%m-%d")
    msg["Subject"] = f"Fresher Jobs (RapidAPI) in India for: {', '.join(roles)} - {date_str}"
    msg["From"] = sender_email
    msg["To"] = recipient_email

    # HTML Body
    html = f"<html><body><h2>Job Search Results for Fresher (<2 Yrs) in India</h2>"
    html += f"<p>Found <b>{len(job_results)}</b> jobs posted <b>today</b> via JSearch (LinkedIn, Indeed, Glassdoor).</p><hr>"
    
    for idx, job in enumerate(job_results, 1):
        html += f"<h3>{idx}. {job['title']} @ {job['company']}</h3>"
        html += f"<ul>"
        html += f"<li><b>Experience Mentioned:</b> {job['experience']}</li>"
        html += f"<li><b>Key Skills:</b> {job['skills']}</li>"
        html += f"<li><b>Posted:</b> {job['posted']}</li>"
        html += f"<li><b>Apply Link:</b> <a href='{job['link']}'>Click Here</a></li>"
        html += f"</ul>"
    
    html += "</body></html>"
    
    part = MIMEText(html, "html")
    msg.attach(part)
    
    try:
        # Connect to Gmail SMTP server
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.ehlo()
        server.starttls()
        # Login with App Password
        server.login(sender_email, email_password)
        # Send Email
        server.sendmail(sender_email, recipient_email, msg.as_string())
        server.quit()
        print(f"Successfully sent email to {recipient_email} with {len(job_results)} jobs!")
    except Exception as e:
        print(f"Failed to send email: {e}")
        print("Please verify your App Password and ensure it is correct.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Find Fresher Jobs via API and Email Results")
    
    default_roles = ["Software Engineer", "SDE1", "Software Development Engineer", "Full Stack Developer", "Backend Developer", "Frontend Developer"]
    parser.add_argument("--roles", nargs="+", default=default_roles, help="List of roles to search for.")
    
    args = parser.parse_args()
    
    TARGET_EMAIL = "gopalakrishnasista2004@gmail.com"
    EMAIL_PASSWORD = os.environ.get('GMAIL_APP_PASSWORD')
    RAPIDAPI_KEY = os.environ.get('RAPIDAPI_KEY')
    
    if not EMAIL_PASSWORD:
        print("ERROR: Environment variable GMAIL_APP_PASSWORD not set in .env")
        sys.exit(1)
        
    if not RAPIDAPI_KEY:
        print("ERROR: Environment variable RAPIDAPI_KEY not set in .env")
        print("Please create an account on RapidAPI, subscribe to 'JSearch', and paste your key in .env")
        sys.exit(1)
        
    print(f"Searching for jobs (0-2 years) in India posted TODAY for roles: {', '.join(args.roles)}")
    
    all_jobs = []
    
    for role in args.roles:
        jobs = fetch_jobs_from_api(role, RAPIDAPI_KEY)
        all_jobs.extend(jobs)
        
    print(f"Total fresher jobs found: {len(all_jobs)}")
    
    # Send all jobs collected
    send_email(TARGET_EMAIL, EMAIL_PASSWORD, all_jobs, args.roles)
