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

    message.set_content("Thanks For your Participation in our club event. I hope You will Surely Join Us again. Here is your attactched certificate of participation")

    message["To"] = to
    message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
    message["Subject"] = "Linpack Club Event Certificate"
    
    attachment_filename = f"certificates2/{reg}_certificate.png"
    type_subtype, _ = mimetypes.guess_type(attachment_filename)
    maintype, subtype = type_subtype.split("/")

    with open(attachment_filename, "rb") as fp:
        attachment_data = fp.read()
    message.add_attachment(attachment_data, maintype, subtype)

    # encoded message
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


data = pd.read_csv("data.csv")
emails = data.to_dict()["Email Address"]
regno = data.to_dict()["Registration Number"]

emailids = {}

for key in emails.keys():
    emailids[regno[key]] = emails[key]

for key in emailids:
    gmail_send_message(emailids.get(key),key)




# smtp_server = 'smtp.gmail.com'
# smtp_port = 587  # Change this if your SMTP server uses a different port
# smtp_username = 'linpackclub@gmail.com'
# smtp_password = '#linpack2003'

# from_address = 'linpackclub@gmail.com'



# # with smtplib.SMTP(smtp_server, smtp_port) as server:
# #     server.starttls()
# #     server.login(smtp_username, smtp_password)
# #     for key in emailids.keys():
# #         msg = MIMEMultipart()
# #         msg['From'] = from_address
# #         # msg['To'] = emailids[key]
# #         msg['To'] = "braindraineng@gmail.com"
# #         msg['Subject'] = "Linpack Club Event Ticket"
# #         msg.attach(MIMEText("", 'plain'))

# #         attachment_path=f".\\certificates\\${key.upper()}_certificate.png"

# #         with open(attachment_path, 'rb') as attachment:
# #             image = MIMEImage(attachment.read(), name=os.path.basename(attachment_path))
# #             msg.attach(image)
        
# #         server.sendmail(from_address, to_address, msg.as_string())

