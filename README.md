# Advanced Job Search Agent (API-Powered)

A Python script that searches via the **RapidAPI JSearch** endpoint (combining LinkedIn, Indeed, Glassdoor, and thousands of tech sites) for jobs across India matching <2 years of experience.

## Prerequisites

1.  **Python 3.x** installed on your system.
2.  **Gmail App Password**:
    *   Go to your [Google Account > Security](https://myaccount.google.com/security).
    *   Select **2-Step Verification** > **App passwords** (at the bottom).
    *   Create a new App password for "Python Script".
    *   Copy the generated 16-character password.
3.  **RapidAPI Key**:
    *   Go to [RapidAPI JSearch](https://rapidapi.com/letscrape-6bRBa3QG1q/api/jsearch) (or search for "JSearch" published by OpenWeb Ninja on RapidAPI) and create a free account.
    *   Click "Subscribe to Test" and choose the free Basic tier.
    *   Copy your `X-RapidAPI-Key`.

## Setup
1. Inside this folder, open the `.env` file that was created.
2. Fill it out completely like this:

```env
GMAIL_APP_PASSWORD="your_16_character_app_password_here"
RAPIDAPI_KEY="your_long_rapidapi_key_here"
```

## Running the Script Locally
After saving your `.env` file, simply run:

```bash
python job_agent.py
```

## Cloud Deployment (Automated Daily Runs)
This repository is configured to run automatically every day at **9:00 AM IST** using **GitHub Actions**, completely for free!

For the automated runner to work, it needs access to your passwords securely:
1. Go to your repository on GitHub.
2. Click on **Settings** > **Secrets and variables** > **Actions**.
3. Click **New repository secret**.
4. Create the following two secrets with the exact names:
   * Name: `GMAIL_APP_PASSWORD` | Secret: *Your 16-character app password*
   * Name: `RAPIDAPI_KEY` | Secret: *Your RapidAPI key*

Once added, the script will automatically wake up every day, search for new jobs, and email you. You can also manually trigger it by going to the **Actions** tab in GitHub, selecting the workflow, and clicking **Run workflow**.

The script will:
1. Scrape **TimesJobs** for the roles you specified.
2. Filter for jobs in **India** requiring **0-2 years of experience**.
3. Filter for jobs posted **today** (last 24-48 hours).
4. Send an email with an organized HTML list of the results to **gopalakrishnasista2004@gmail.com**.
