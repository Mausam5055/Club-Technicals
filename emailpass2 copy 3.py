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
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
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

body='''
<html>
    <head>
        <style>
            body {
                font-family: 'Helvetica Neue', Arial, sans-serif;
                background-color: #f8f9fa;
                margin: 0;
                padding: 0;
            }
            .container {
                width: 80%;
                max-width: 700px;
                margin: 30px auto;
                background-color: #fff;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            }
            h1 {
                font-size: 26px;
                color: #343a40;
                margin-bottom: 20px;
            }
            p {
                font-size: 16px;
                color: #495057;
                line-height: 1.6;
                margin-bottom: 15px;
            }
            .highlight {
                color: #007bff;
                font-weight: bold;
            }
            .meet-info {
                margin-top: 20px;
                padding: 20px;
                background-color: #e9f5ff;
                border-radius: 8px;
                border: 1px solid #cfe2ff;
                color: #0056b3;
            }
            .meet-info p {
                margin-bottom: 10px;
            }
            .footer {
                margin-top: 30px;
                font-size: 14px;
                color: #6c757d;
            }
            .footer a {
                color: #007bff;
                text-decoration: none;
            }
            .footer a:hover {
                text-decoration: underline;
            }
            .btn {
                display: inline-block;
                background-color: #007bff;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                text-decoration: none;
                font-size: 16px;
                margin-top: 20px;
            }
            .btn:hover {
                background-color: #0056b3;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Congratulations! You’ve Been Shortlisted</h1>
            <p>Dear Applicant,</p>
            <p>We are pleased to inform you that you have been <span class="highlight">shortlisted</span> for the Linpack Club recruitment process. We’re excited to have you participate in the next round of interviews!</p>
            <p>Please find your <span class="highlight">Google Meet link</span> and your interview time will be 8.30 PM .</p>
            
            <div class="meet-info">
                <p><strong>Your Google Meet link:</strong></p>
                <p><a href="https://meet.google.com/xga-vuih-atp" target="_blank" class="btn">Join Google Meet</a></p>
                <p><strong>Instructions to Join:</strong></p>
                <ul>
                    <li>Ensure you have a stable internet connection.</li>
                    <li>Please join the meeting 5 minutes before your scheduled time.</li>
                    <li>Use your official name when joining the meeting.</li>
                    <li>Be prepared to present yourself and discuss your application.</li>
                </ul>
            </div>

            <p> If you face any issues, feel free to reach out to us.</p>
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

'''

def gmail_send_message(to, reg):
  """Create and send an email message
  Print the returned  message id
  Returns: Message object, including message id

  Load pre-authorized user credentials from the environment.
  TODO(developer) - See https://developers.google.com/identity
  for guides on implementing OAuth2 for the application.
  """
  creds = get_credentials()

  try:
    service = build("gmail", "v1", credentials=creds)
    message = EmailMessage()

    message.add_alternative(body, subtype="html")

    message["To"] = to
    message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
    message["Subject"] = "Linpack Club Recruitment "
    
    # attachment_filename = f"certificates/{reg}_certificate.png"
    
    # type_subtype, _ = mimetypes.guess_type(attachment_filename)
    # maintype, subtype = type_subtype.split("/")

    # with open(attachment_filename, "rb") as fp:
    #     attachment_data = fp.read()
    # message.add_attachment(attachment_data, maintype, subtype, filename=f"{reg}_ticket.png")

    # encoded message
    
    
    
    # excel_filename = "./LINPACK_Recruitment_TERM2.xlsx"
    # if os.path.exists(excel_filename):
    #         attachment_filename = os.path.basename(excel_filename)
    #         mime_type, _ = mimetypes.guess_type(excel_filename)
    #         mime_type, mime_subtype = mime_type.split('/', 1)

    #         with open(excel_filename, "rb") as file:
    #             message.add_attachment(file.read(),
    #                                    maintype=mime_type,
    #                                    subtype=mime_subtype,
    #                                    filename=attachment_filename)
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

emailids = {}

for key in emails.keys():
    emailids[regno[key]] = emails[key]

for key in emailids:
    gmail_send_message(emailids.get(key), key)
    print(emailids.get(key), key)

