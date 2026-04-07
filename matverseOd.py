import pandas as pd
from email.message import EmailMessage
import base64
import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def get_credentials():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json')
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return creds

def gmail_send_message(to):
    """Send an email with Google Form links."""
    body = '''
    <html>
    <body>
        <div class="container">
            <h1>Important Links for the Event</h1>
            <p>Dear Participant,</p>
            <p>Thank you for registering for our event. Below are the important links for the event:</p>
            <ul>
                <li><strong>OD Time Filling Form:</strong> <a href="https://forms.gle/z3VXLZ5YhazWQAHz8">Click here to fill the OD time</a></li>
            </ul>
            <p>Please ensure to complete these forms at your earliest convenience.</p>
            <p>Warm regards,</p>
            <p>The <strong>Linpack Club</strong> Team</p>
            <div class="footer">
                <p>Follow us on social media:</p>
                <p>
                    <a href="https://www.linkedin.com/company/linpack-club-vit-bhopal-university">LinkedIn</a> | 
                    <a href="https://www.instagram.com/linpack_club_vit_bhopal">Instagram</a>
                </p>
            </div>
        </div>
    </body>
    </html>
    '''

    creds = get_credentials()

    try:
        service = build("gmail", "v1", credentials=creds)
        message = EmailMessage()

        message.add_alternative(body, subtype="html")

        message["To"] = to
        message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
        message["Subject"] = "Important Links for the Event"

        # Encode and send message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {"raw": encoded_message}
        send_message = (
            service.users()
            .messages()
            .send(userId="me", body=create_message)
            .execute()
        )
        print(f'Message sent to {to}, Message Id: {send_message["id"]}')
    except HttpError as error:
        print(f"An error occurred: {error}")

# Read data from the CSV file
data = pd.read_csv("data.csv", encoding='utf-8')

# Send emails to each team
for _, row in data.iterrows():
    team_email = row["Email Address"]
    gmail_send_message(team_email)
