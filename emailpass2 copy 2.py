import pandas as pd
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
import smtplib
import os

import base64
import os
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

import mimetypes
from email.mime.audio import MIMEAudio
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.text import MIMEText

import google.auth
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def get_credentials():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json')
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return creds


def gmail_send_message(to, reg, timing,Applicant,cc_list=None, bcc_list=None):
  """Create and send an email message
  Print the returned  message id
  Returns: Message object, including message id

  Load pre-authorized user credentials from the environment.
  TODO(developer) - See https://developers.google.com/identity
  for guides on implementing OAuth2 for the application.
  """
  body=f"""
    <html>
        <head>
            <style>
                body {{
                    font-family: 'Helvetica Neue', Arial, sans-serif;
                    background-color: #f8f9fa;
                    margin: 0;
                    padding: 0;
                }}
                .container {{
                    width: 80%;
                    max-width: 700px;
                    margin: 30px auto;
                    background-color: #fff;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
                }}
                h1 {{
                    font-size: 26px;
                    color: #343a40;
                    margin-bottom: 20px;
                }}
                p {{
                    font-size: 16px;
                    color: #495057;
                    line-height: 1.6;
                    margin-bottom: 15px;
                }}
                .highlight {{
                    color: #007bff;
                    font-weight: bold;
                }}
                .meet-info {{
                    margin-top: 20px;
                    padding: 20px;
                    background-color: #e9f5ff;
                    border-radius: 8px;
                    border: 1px solid #cfe2ff;
                    color: #0056b3;
                }}
                .meet-info p {{
                    margin-bottom: 10px;
                }}
                .footer {{
                    margin-top: 30px;
                    font-size: 14px;
                    color: #6c757d;
                }}
                .footer a {{
                    color: #007bff;
                    text-decoration: none;
                }}
                .footer a:hover {{
                    text-decoration: underline;
                }}
                .btn {{
                    display: inline-block;
                    background-color: #007bff;
                    color: white;
                    padding: 10px 20px;
                    border-radius: 5px;
                    text-decoration: none;
                    font-size: 16px;
                    margin-top: 20px;
                }}
                .btn:hover {{
                    background-color: #0056b3;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Congratulations! You’ve Been Shortlisted</h1>
                <p>Dear {Applicant},</p>
                <p>We are pleased to inform you that you have been <span class="highlight">shortlisted</span> for the Linpack Club recruitment process. We’re excited to have you as participant in the next round of interviews!</p>
                <p>Your interview is scheduled for <span class="highlight">{timing} 8-October-2024</span>. Please find the <span class="highlight">Google Meet link</span> and <span class="highlight">WhatsApp group link</span> below for further instructions:</p>
                
                <div class="meet-info">
                    <p><strong>Google Meet link:</strong></p>
                    <p><a href="https://meet.google.com/juc-yicv-fdf" target="_blank" class="btn">Join Google Meet</a></p>
                    <p><strong>WhatsApp Group link:</strong></p>
                    <p><a href="https://chat.whatsapp.com/HhVOW5kFavx5CdfxSYv8bw" target="_blank" class="btn">Join WhatsApp Group</a></p>
                    <p><strong>Instructions to Join:</strong></p>
                    <ul>
                        <li>Ensure you have a stable internet connection.</li>
                        <li>Please join the meeting 5 minutes before your scheduled time.</li>
                        <li>Use your official name when joining the meeting.</li>
                        <li>Be prepared to present yourself and discuss your application.</li>
                    </ul>
                </div>

                <p>If you face any issues, feel free to reach out to us.</p>
                <p class="highlight">Best of luck,</p>
                <p class="highlight">Linpack Club Recruitment Team</p>

                <div class="footer">
                    <p>If you have any questions, contact us at <a href="mailto:linpack@vitbhopal.ac.in">linpack@vitbhopal.ac.in</a>.</p>
                    <p>Stay connected with us on social media:</p>
                    <p>
                        <a href="https://www.linkedin.com/company/linpack-club-vit-bhopal-university">LinkedIn</a> | 
                        <a href="https://www.instagram.com/linpack_club_vit_bhopal">Instagram</a>
                    </p>
                </div>
            </div>
        </body>
    </html>
    """
  creds = get_credentials()

  try:
    service = build("gmail", "v1", credentials=creds)
    message = EmailMessage()

    message.add_alternative(body, subtype="html")

    message["To"] = to
    if cc_list:
            message["Cc"] = ", ".join(cc_list)  # Join multiple emails into a single string
    if bcc_list:
            message["Bcc"] = ", ".join(bcc_list)
    message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
    message["Subject"] = "Linpack Club Recruitment "
    
    encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

    create_message = {"raw": encoded_message}
    # pylint: disable=E1101
    send_message = (
        service.users()
        .messages()
        .send(userId="me", body=create_message)
        .execute()
    )
    print(f'Message Id: {send_message["id"]}')
  except HttpError as error:
    print(f"An error occurred: {error}")
    send_message = None
  return send_message


data = pd.read_csv("data.csv", encoding='utf-8')
emails = data.to_dict()["Email Address"]
regno = data.to_dict()["Registration Number"]
timings = data.to_dict()["Interview Time"]
Applicants = data.to_dict()["Applicant"]
static_cc = []  # Replace with actual CC emails
static_bcc = [''] 
emailids = {}

for key in emails.keys():
    emailids[regno[key]] = {'email': emails[key], 'time': timings[key], 'Applicant': Applicants[key],}

for key in emailids:
    gmail_send_message(emailids[key]['email'], key, emailids[key]['time'], emailids[key]['Applicant'], static_cc,  # Pass the static CC list
        static_bcc  )
    print(emailids[key]['email'], key, emailids[key]['time'], emailids[key]['Applicant'])

