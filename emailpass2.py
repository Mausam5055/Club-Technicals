import pandas as pd
from email.message import EmailMessage
import smtplib
import os
import base64
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import mimetypes
from googleapiclient.errors import HttpError

# Define the scope for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

# Function to get Google API credentials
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

# HTML template for the email body
body_template = '''
<html>
    <head>
        <style>
            body {{ font-family: 'Helvetica Neue', Arial, sans-serif; background-color: #f8f9fa; margin: 0; padding: 0; }}
            .container {{ width: 80%; max-width: 700px; margin: 30px auto; background-color: #fff; padding: 30px; border-radius: 10px; box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1); }}
            h1 {{ font-size: 26px; color: #343a40; margin-bottom: 20px; }}
            p {{ font-size: 16px; color: #495057; line-height: 1.6; margin-bottom: 15px; }}
            .highlight {{ color: #007bff; font-weight: bold; }}
            .footer {{ margin-top: 30px; font-size: 14px; color: #6c757d; }}
            .footer a {{ color: #007bff; text-decoration: none; }}
            .footer a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Congratulations! You’ve Been Selected for the {{ team }} Team</h1>
            <p>Dear {{ name }},</p>
            <p>We are thrilled to announce that you have been <span class="highlight">successfully selected</span> for the <span class="highlight">{{ team }}</span> at Linpack Club!</p>
            <p>Your skills and passion stood out, and we are excited to have you join our team. Your contributions will be invaluable as we work on exciting projects together.</p>
            <p>Please find your appointment letter attached to this email, detailing your role, responsibilities, and next steps.</p>
            <p>We look forward to your participation and can't wait to see the impact you will make in our team!</p>
            <p class="highlight">Best regards,</p>
            <p class="highlight">Linpack Club Recruitment Team</p>
            <div class="footer">
                <p>If you have any questions, feel free to contact us at <a href="mailto:linpack@vitbhopal.ac.in">linpack@vitbhopal.ac.in</a>.</p>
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

# Function to send email via Gmail API
def gmail_send_message(to, name, team, reg):
    creds = get_credentials()
    try:
        service = build("gmail", "v1", credentials=creds)
        message = EmailMessage()

        # Fill the HTML body with name and team
        body = body_template.replace("{{ name }}", name).replace("{{ team }}", team)

        message.add_alternative(body, subtype="html")
        message["To"] = to
        message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
        message["Subject"] = "Linpack Club Recruitment"

        # Attachment: Appointment letter
        appointment_filename = f"output_images/{reg}_with_qr.png"  # Adjust path as needed

        # Check if appointment letter exists
        if os.path.exists(appointment_filename):
            type_subtype, _ = mimetypes.guess_type(appointment_filename)
            maintype, subtype = type_subtype.split("/")
            with open(appointment_filename, "rb") as file:
                message.add_attachment(file.read(), maintype, subtype, filename=os.path.basename(appointment_filename))
        else:
            print(f"Appointment letter for {reg} not found.")

        # Encode and send the message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {"raw": encoded_message}
        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        print(f'Message Id: {send_message["id"]}')
    except HttpError as error:
        print(f"An error occurred: {error}")

# Load data from CSV
data = pd.read_csv("data1.csv", encoding='utf-8')
emails = data["Email Address"].tolist()
names = data["Name"].tolist()  # Ensure there's a "Name" column in your CSV
regnos = data["Registration Number"].tolist()
teams = data["Team"].tolist()  # Ensure there's a "Team" column in your CSV

# Send emails to each recipient
for index in range(len(emails)):
    gmail_send_message(emails[index], names[index], teams[index], regnos[index])
    print(f"Email sent to {names[index]} at {emails[index]}")
