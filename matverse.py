# import pandas as pd
# from email.message import EmailMessage
# import base64
# import os
# from google.auth.transport.requests import Request
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from googleapiclient.discovery import build
# from googleapiclient.errors import HttpError
# import mimetypes

# SCOPES = ['https://www.googleapis.com/auth/gmail.send']

# def get_credentials():
#     creds = None
#     if os.path.exists('token.json'):
#         creds = Credentials.from_authorized_user_file('token.json')
#     if not creds or not creds.valid:
#         if creds and creds.expired and creds.refresh_token:
#             creds.refresh(Request())
#         else:
#             flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
#             creds = flow.run_local_server(port=0)
#         with open('token.json', 'w') as token:
#             token.write(creds.to_json())
#     return creds


# def attach_file(message, file_path):
#     """Attach a file to the email message."""
#     if not os.path.exists(file_path):
#         print(f"File {file_path} not found.")
#         return
#     mime_type, _ = mimetypes.guess_type(file_path)
#     mime_type, mime_subtype = mime_type.split('/', 1)
#     with open(file_path, 'rb') as file:
#         message.add_attachment(file.read(), maintype=mime_type, subtype=mime_subtype, filename=os.path.basename(file_path))


# def gmail_send_message(to, team_tickets):
#     """Send an email with all team tickets attached."""
#     body = '''
#     <body>
#             <body>
#     <div class="container">
#         <h1>Event Tickets for Your Team</h1>
#         <p>Dear Participant,</p>
#         <p>Thank you for registering for our event. Attached are the tickets for all the members of your team.</p>
#         <p>Please ensure to share the tickets with your team members and bring a digital copy for entry.</p>
#         <p class="highlight">Stream Link:</p>
#         <p><a href="https://stream.meet.google.com/stream/d1d9649e-c3d2-4acf-937d-75f3cf3188cd">Click here to join the live stream</a></p>
#         <p class="highlight">Event Timing:</p>
#         <p>Day 1: December 9th, 2024, 1.30 PM to 2.30PM</p>
#         <p class="highlight">We look forward to seeing you there!</p>
#         <p class="highlight">Warm regards,</p>
#         <p>The <span class="highlight">Linpack Club</span> Team</p>
#         <div class="footer">
#             <p>Follow us on social media:</p>
#             <p>
#                 <a href="https://www.linkedin.com/company/linpack-club-vit-bhopal-university">LinkedIn</a> | 
#                 <a href="https://www.instagram.com/linpack_club_vit_bhopal">Instagram</a>
#             </p>
#             <p>Thank you for your participation!</p>
#         </div>
#     </div>
# </body>
# </html>

#     '''
    
#     creds = get_credentials()

#     try:
#         service = build("gmail", "v1", credentials=creds)
#         message = EmailMessage()

#         message.add_alternative(body, subtype="html")

#         message["To"] = to
#         message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
#         message["Subject"] = "Linpack Club Tickets"

#         # Attach each team member's ticket
#         for ticket in team_tickets:
#             attach_file(message, ticket)

#         # Encode and send message
#         encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
#         create_message = {"raw": encoded_message}
#         send_message = (
#             service.users()
#             .messages()
#             .send(userId="me", body=create_message)
#             .execute()
#         )
#         print(f'Message sent to {to}, Message Id: {send_message["id"]}')
#     except HttpError as error:
#         print(f"An error occurred: {error}")


# # Read data from the CSV file
# data = pd.read_csv("data.csv", encoding='utf-8')

# # Create a dictionary mapping email addresses to team tickets
# email_tickets = {}

# for _, row in data.iterrows():
#     team_email = row["Email Address"]
#     team_tickets = []

#     for i in range(1, 5):  # Process up to 4 team members
#         member_name = row.get(f"Registration Number of Member {i}")
#         if pd.isna(member_name):  # Stop if no more members
#             break
#         ticket_filename = f"event_tickets1/{member_name}.png"
#         team_tickets.append(ticket_filename)

#     # Add to the dictionary
#     if team_email not in email_tickets:
#         email_tickets[team_email] = team_tickets
#     else:
#         email_tickets[team_email].extend(team_tickets)

# # Send emails to each team with their tickets
# for email, tickets in email_tickets.items():
#     gmail_send_message(email, tickets)

import pandas as pd
from email.message import EmailMessage
import base64
import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import mimetypes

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

def attach_file(message, file_path):
    """Attach a file to the email message."""
    if not os.path.exists(file_path):
        print(f"File {file_path} not found.")
        return False
    mime_type, _ = mimetypes.guess_type(file_path)
    mime_type, mime_subtype = mime_type.split('/', 1)
    with open(file_path, 'rb') as file:
        message.add_attachment(file.read(), maintype=mime_type, subtype=mime_subtype, filename=os.path.basename(file_path))
    return True

def gmail_send_message(to, team_tickets):
    """Send an email with all team tickets attached."""
    if not to or not isinstance(to, str) or '@' not in to:
        print(f"Invalid email address: {to}")
        return

    body = '''
    <body>
    <div class="container">
        <h1>Participation Certificates</h1>
        <p>Dear {Name of member 1},</p>
        <p>Thank you for participating in our event. Attached are the participation certificates for all the members of your team.</p>
        <p>Please share these certificates with your team members as a token of your contribution to the event.</p>
        <p class="highlight">We look forward to your continued participation in future events!</p>
        <p class="highlight">Warm regards,</p>
        <p>The Linpack Club Team</p>
    </div>
    <div class="footer">
             <p>Follow us on social media:</p>
             <p> Photos will be shared in our whatsapp group</p>
             <p>
                 <a href="https://www.linkedin.com/company/linpack-club-vit-bhopal-university">LinkedIn</a> | 
                 <a href="https://www.instagram.com/linpack_club_vit_bhopal">Instagram</a>
                 <a href="https://chat.whatsapp.com/Khp5anTmzEw0ELPkbKsT3D">Whatsapp</a>
             </p>
             <p>Thank you for your participation!</p>
         </div>
    </body>
    '''

    creds = get_credentials()

    try:
        service = build("gmail", "v1", credentials=creds)
        message = EmailMessage()

        message.add_alternative(body, subtype="html")

        message["To"] = to
        message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
        message["Subject"] = "Linpack Club Tickets"

        # Attach each team member's ticket
        for ticket in team_tickets:
            if not attach_file(message, ticket):
                print(f"Skipping missing file: {ticket}")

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

# Create a dictionary mapping email addresses to team tickets
email_tickets = {}

for _, row in data.iterrows():
    team_email = row["Email Address"].strip()
    team_tickets = []

    for i in range(1, 5):  # Process up to 4 team members
        name_col = f"Name of Member {i}"
        reg_col = f"Registration Number of Member {i}"

        if reg_col in row and not pd.isna(row[reg_col]):
            registration_number = str(row[reg_col]).strip()
            ticket_filename = f"Final_certificates/{registration_number}.png"

            if os.path.exists(ticket_filename):
                team_tickets.append(ticket_filename)

    if not team_tickets:
        print(f"No tickets found for {team_email}. Skipping email.")
        continue

    # Add to the dictionary
    if team_email not in email_tickets:
        email_tickets[team_email] = team_tickets
    else:
        email_tickets[team_email].extend(team_tickets)

# Send emails to each team with their tickets
for email, tickets in email_tickets.items():
    gmail_send_message(email, tickets)
