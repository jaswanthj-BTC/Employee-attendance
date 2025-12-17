from email.mime.multipart import MIMEMultipart
import re
from dotenv import load_dotenv
import pandas as pd
import smtplib
import os
from email.mime.text import MIMEText

#===============Load email info==========
load_dotenv()
SMTP_SERVER = os.getenv('SMTP_SERVER')
SMTP_PORT = os.getenv('SMTP_PORT')
SENDER_EMAIL = os.getenv('SENDER_EMAIL')
SENDER_PASSWORD = os.getenv('SENDER_PASSWORD')

if not SMTP_SERVER or not SMTP_PORT:
    raise ValueError("SMTP_SERVER or SMTP_PORT not loaded. Check your .env file")

if not SENDER_EMAIL or not SENDER_PASSWORD:
    raise ValueError("Email credentials not loaded. Check your .env file")

#--------------Read email template------------

with open("email_template.txt","r") as file:
    EMAIL_TEMPLATE = file.read()

#----------------Email Sender---------------

def send_email(to_emails, subject, content):
    msg = MIMEMultipart()
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = ", ".join(to_emails)

    msg.attach(MIMEText(content, "plain"))

    with smtplib.SMTP(SMTP_SERVER, int(SMTP_PORT)) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, to_emails, msg.as_string())


#-------email----------------

def seperate_emails(email_cell):
    if not email_cell:
        return []

    # Split by comma, newline, or any amount of whitespace
    parts = re.split(r'[,\n\s]+', str(email_cell))

    # Clean and keep valid-looking emails
    emails = [email.strip() for email in parts if email.strip()]

    return emails


#-------------find placeholder-------------------

def read():
    df = pd.read_excel("Book (1).xlsx")

    for _, row in df.iterrows():
        name = row["employee_name"]
        attended = row["hours_attend"]
        required = row["hours_required"]

        recipients = seperate_emails(row["emails"])

        email_body = EMAIL_TEMPLATE.format(name=name, attended=attended, required=required)
        send_email(to_emails=recipients, subject="Employee Report", content=email_body)

        print(f"Email sent to {name} {recipients}"),


if __name__ == "__main__":
    read()
