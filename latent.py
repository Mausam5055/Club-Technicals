# import pandas as pd
# from email.message import EmailMessage
# import base64
# import os
# import mimetypes
# from google.auth.transport.requests import Request
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from googleapiclient.discovery import build
# from googleapiclient.errors import HttpError

# SCOPES = ['https://www.googleapis.com/auth/gmail.send']

# def get_credentials():
#     """Retrieve or refresh Google credentials for Gmail API."""
#     creds = None
#     try:
#         if os.path.exists('token.json'):
#             creds = Credentials.from_authorized_user_file('token.json')
        
#         if not creds or not creds.valid:
#             if creds and creds.expired and creds.refresh_token:
#                 creds.refresh(Request())
#             else:
#                 flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
#                 creds = flow.run_local_server(port=0)

#             with open('token.json', 'w') as token:
#                 token.write(creds.to_json())

#     except Exception as e:
#         print(f"❌ Error retrieving credentials: {e}")
#         exit(1)
    
#     return creds

# def attach_file(message, file_path):
#     """Attach a file to the email message."""
#     try:
#         if not os.path.exists(file_path):
#             print(f"⚠️ File {file_path} not found, skipping attachment.")
#             return False
        
#         mime_type, _ = mimetypes.guess_type(file_path)
#         if not mime_type:
#             print(f"⚠️ Could not determine MIME type for {file_path}, skipping.")
#             return False
        
#         mime_type, mime_subtype = mime_type.split('/', 1)
        
#         with open(file_path, 'rb') as file:
#             message.add_attachment(file.read(), maintype=mime_type, subtype=mime_subtype, filename=os.path.basename(file_path))
        
#         return True

#     except Exception as e:
#         print(f"❌ Error attaching file {file_path}: {e}")
#         return False

# def gmail_send_message(to, team_tickets):
#     """Send an email with all team tickets attached."""
#     if not to or not isinstance(to, str) or '@' not in to:
#         print(f"⚠️ Invalid email address: {to}, skipping.")
#         return

#     body = '''
#     <body>
#     <div class="container">
#         <h1>Advitya 2025: Annual Fest at VIT Bhopal University</h1>
#         <p>Dear Participant,</p>
#         <p>Thank you for registering for our event. Attached are the tickets for all the members of your team.</p>
#         <p>Here are the event details:</p>
#         <ul>
#             <li><strong>Date:</strong> 22 February 2025</li>
#             <li><strong>Venue:</strong> Rooms AB 416, 417</li>
#             <li><strong>Duration:</strong> 9.30 AM to 4.30 PM</li>
#         </ul>
#         <h2>Game Schedule :</h2>
#         <ul>
#             <li>09:30 - 10:00 AM → Buffer Time & Club Intro</li>
#             <li>10:00 - 10:30 AM → Game Rules & Point System</li>
#             <li>10:30 - 11:15 AM → Modified Blindfold 🏆</li>
#             <li>11:15 - 12:00 PM → Ice Cream Fight 🏆</li>
#             <li>12:00 - 12:45 PM → Face Painting 🏆</li>
#             <li>12:45 - 1:15 PM → Hackathon Webinar 🏆</li>
#             <li>✔ Judging Hackathon Results</li>
#             <li>✔ DJ Jamming Session 🎶</li>
#             <li>✔ Hackathon Webinar 💻</li>
#             <li>1:15 - 1:45 PM → Pop The Balloon 🏆</li>
#             <li>1:45 - 2:25 PM → Lip Sync Battle 🏆</li>
#             <li>2:25 - 3:00 PM → Mystery Box Charades 🏆</li>
#             <li>3:00 - 4:00 PM → The Latent Show / Quiz & Meme Contest for latent performer our team will reach out to you.🏆</li>
#             <li>4:00 - 4:30 PM → Flute & Song Performance + Winner Announcement</li>
#             <li> Many more exciting games and activities! Dj will be played throughout the event.</li>
#         </ul>

#         <h2>🏆 Exciting Prizes & Extra Rewards 🎁</h2>
#         <ul>
#             <li>🏅 Trophies for winners of each round!</li>
#             <li>🎁 Memorable gifts for overall event champions!</li>
#             <li>🔥 If performing in latent you can bring your two friends as audience!</li>
#             <li>🔥 Earn extra points! Wear the most mismatched outfit, post a photo, tag us on Instagram before the event!</li>
#             <li>🔥 Certificates for all participants can download anytime! </li>
#         </ul>

#         <p>📢 Interested in the Hackathon? <a href="https://forms.gle/q7K7VkfCU22nLZ4y9">Register here</a></p>
#         <p>🎵 <a href="https://forms.gle/UXc2nkPT2uQe2PE19">Suggest a song for the DJ session</a></p>
#         <p>🎯 Don’t miss this opportunity to learn, grow, and have fun! Save the dates, bring your energy, and be part of this exhilarating experience! 🌟</p>
#         <p>🎯 For any queries mail will be fastest point of solution.</p>
        
#         <p>Warm regards,</p>
#         <p>The Linpack Club Team</p>
#     </div>
    
#     <div class="footer">
#         <p>Follow us on social media:</p>
#         <p><a href="https://www.linkedin.com/company/linpack-club-vit-bhopal-university">LinkedIn</a> | <a href="https://chat.whatsapp.com/BIXNysCFyysGoFOVo3d3eI">WhatsApp</a> | <a href="https://linpack.vercel.app">Website</a> </p>
#         <p>For any inquiries, contact: linpack@vitbhopal.ac.in</p>
#     </div>
# </body>

#     '''

#     creds = get_credentials()

#     try:
#         service = build("gmail", "v1", credentials=creds)
#         message = EmailMessage()
#         message.add_alternative(body, subtype="html")
#         message["To"] = to
#         message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
#         message["Subject"] = "Linpack Club Event Details & Tickets"

#         # Attach team tickets
#         for ticket in team_tickets:
#             attach_file(message, ticket)

#         # Encode and send message
#         encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
#         create_message = {"raw": encoded_message}
#         send_message = service.users().messages().send(userId="me", body=create_message).execute()
        
#         print(f'✅ Email sent to {to}, Message Id: {send_message["id"]}')
    
#     except HttpError as error:
#         print(f"❌ Error sending email to {to}: {error}")

# # Read data from the CSV file
# try:
#     data = pd.read_csv("data2.csv", encoding='utf-8')
# except Exception as e:
#     print(f"❌ Error reading CSV file: {e}")
#     exit(1)

# # Create a dictionary mapping email addresses to team tickets
# email_tickets = {}

# for _, row in data.iterrows():
#     team_email = row.get("Email Address", "").strip()
#     if not team_email or '@' not in team_email:
#         print(f"⚠️ Skipping invalid email: {team_email}")
#         continue

#     team_tickets = []
#     for i in range(1, 5):
#         reg_col = f"Registration Number of Member {i}"
#         if reg_col in row and not pd.isna(row[reg_col]):
#             registration_number = str(row[reg_col]).strip()
#             ticket_filename = f"event_tickets2/{registration_number}.png"
#             if os.path.exists(ticket_filename):
#                 team_tickets.append(ticket_filename)
    
#     if team_tickets:
#         email_tickets[team_email] = team_tickets
#     else:
#         print(f"⚠️ No tickets found for {team_email}, skipping email.")

# # Send emails to each team
# for email, tickets in email_tickets.items():
#     gmail_send_message(email, tickets)



# import pandas as pd
# from email.message import EmailMessage
# import base64
# import os
# import mimetypes
# from google.auth.transport.requests import Request
# from google.oauth2.credentials import Credentials
# from google_auth_oauthlib.flow import InstalledAppFlow
# from googleapiclient.discovery import build
# from googleapiclient.errors import HttpError

# SCOPES = ['https://www.googleapis.com/auth/gmail.send']

# def get_credentials():
#     """Retrieve or refresh Google credentials for Gmail API."""
#     creds = None
#     try:
#         if os.path.exists('token.json'):
#             creds = Credentials.from_authorized_user_file('token.json')
        
#         if not creds or not creds.valid:
#             if creds and creds.expired and creds.refresh_token:
#                 creds.refresh(Request())
#             else:
#                 flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
#                 creds = flow.run_local_server(port=0)

#             with open('token.json', 'w') as token:
#                 token.write(creds.to_json())

#     except Exception as e:
#         print(f"❌ Error retrieving credentials: {e}")
#         exit(1)
    
#     return creds

# def attach_file(message, file_path):
#     """Attach a file to the email message."""
#     try:
#         if not os.path.exists(file_path):
#             print(f"⚠️ File {file_path} not found, skipping attachment.")
#             return False
        
#         mime_type, _ = mimetypes.guess_type(file_path)
#         if not mime_type:
#             print(f"⚠️ Could not determine MIME type for {file_path}, skipping.")
#             return False
        
#         mime_type, mime_subtype = mime_type.split('/', 1)
        
#         with open(file_path, 'rb') as file:
#             message.add_attachment(file.read(), maintype=mime_type, subtype=mime_subtype, filename=os.path.basename(file_path))
        
#         return True

#     except Exception as e:
#         print(f"❌ Error attaching file {file_path}: {e}")
#         return False

# def gmail_send_message(to, team_tickets):
#     """Send an email with all team tickets attached."""
#     if not to or not isinstance(to, str) or '@' not in to:
#         print(f"⚠️ Invalid email address: {to}, skipping.")
#         return

#     body = '''
#     <body>
#     <div class="container" style="font-family: Arial, sans-serif; padding: 20px; background-color: #f4f4f4;">
#         <div style="text-align: center;">
#             <img src="https://rhl24q48b4.ufs.sh/f/eNKjnghcoXDWayK2lsPfVSkqDEn4yNLmMc8lgQjzxeH9svIA" alt="VIT Bhopal Logo" width="200">
#             <h1 style="color: #2c3e50;">🎉 Congratulations! 🎉</h1>
#             <h2 style="color: #16a085;">Certificate of Participation</h2>
#         </div>
        
#         <p>Dear Participant,</p>
#         <p>We are delighted to inform you that you have successfully participated in <strong>Advitya 2025</strong>, the annual fest of <strong>VIT Bhopal University</strong>! Your enthusiasm and active involvement made the event a grand success. 🚀</p>
        
#         <p>Your certificate of participation is attached with this email. 🏆 Keep it as a token of your amazing journey with us!</p>
        
#         <h2>✨ Highlights of our Event 2025 ✨</h2>
#         <ul>
#             <li>🎭 Engaging performances and interactive sessions</li>
#             <li>🎯 Fun-filled games and challenges</li>
#             <li>🎶 DJ sessions and entertainment</li>
#             <li>🎤 The Latent Show - A stage for hidden talents</li>
#             <li>🏆 Prizes, certificates, and everlasting memories!</li>
#         </ul>

#         <h2>🎁 Bonus Rewards & Opportunities</h2>
#         <ul>
#             <li>🔥 Post your event memories on Instagram and tag us for a chance to get featured!</li>
#             <li>🏅 Stay connected for future events, hackathons, and learning opportunities.</li>
#             <li>📢 Want to be part of our organizing team next time? Stay tuned for updates!</li>
#             <li>📢 Want Your best Photos mail us!</li>
#         </ul>

#         <p>We appreciate your participation and hope to see you again next year! 🌟</p>
        
#         <p>Warm regards,</p>
#         <p><strong>The Linpack Club Team</strong></p>
#     </div>
    
#     <div class="footer" style="text-align: center; margin-top: 20px; padding-top: 10px; border-top: 1px solid #ccc;">
#         <p>📢 Stay Connected:</p>
#         <p><a href="https://www.linkedin.com/company/linpack-club-vit-bhopal-university">LinkedIn</a>| <a href="https://www.instagram.com/linpack_club_vit_bhopal/">Instagram</a> | <a href="https://chat.whatsapp.com/BIXNysCFyysGoFOVo3d3eI">WhatsApp</a> | <a href="https://linpack.vercel.app">Website</a></p>
#         <p>📩 Contact us: linpack@vitbhopal.ac.in</p>
#     </div>
# </body>

#     '''

#     creds = get_credentials()

#     try:
#         service = build("gmail", "v1", credentials=creds)
#         message = EmailMessage()
#         message.add_alternative(body, subtype="html")
#         message["To"] = to
#         message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
#         message["Subject"] = "Linpack Club Event Details & Tickets"

#         # Attach team tickets
#         for ticket in team_tickets:
#             attach_file(message, ticket)

#         # Encode and send message
#         encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
#         create_message = {"raw": encoded_message}
#         send_message = service.users().messages().send(userId="me", body=create_message).execute()
        
#         print(f'✅ Email sent to {to}, Message Id: {send_message["id"]}')
    
#     except HttpError as error:
#         print(f"❌ Error sending email to {to}: {error}")

# try:
#     data = pd.read_csv("data3.csv", encoding='utf-8')
# except Exception as e:
#     print(f"❌ Error reading CSV file: {e}")
#     exit(1)

# email_tickets = {}

# for _, row in data.iterrows():
#     team_email = row.get("Email Address", "").strip()
#     if not team_email or '@' not in team_email:
#         print(f"⚠️ Skipping invalid email: {team_email}")
#         continue

#     team_tickets = []
#     for i in range(1, 5):
#         reg_col = f"Registration Number of Member {i}"
#         if reg_col in row and not pd.isna(row[reg_col]):
#             registration_number = str(row[reg_col]).strip()
#             ticket_filename = f"event_tickets2/{registration_number}.png"
#             if os.path.exists(ticket_filename):
#                 team_tickets.append(ticket_filename)
    
#     if team_tickets:
#         email_tickets[team_email] = team_tickets
#     else:
#         print(f"⚠️ No tickets found for {team_email}, skipping email.")

# # Send emails to each team
# for email, tickets in email_tickets.items():
#     gmail_send_message(email, tickets)



import pandas as pd
from email.message import EmailMessage
import base64
import os
import mimetypes
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def get_credentials():
    """Retrieve or refresh Google credentials for Gmail API."""
    creds = None
    try:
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

    except Exception as e:
        print(f"❌ Error retrieving credentials: {e}")
        exit(1)
    
    return creds

def attach_file(message, file_path):
    """Attach a file to the email message."""
    try:
        if not os.path.exists(file_path):
            print(f"⚠️ File {file_path} not found, skipping attachment.")
            return False
        
        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type:
            print(f"⚠️ Could not determine MIME type for {file_path}, skipping.")
            return False
        
        mime_type, mime_subtype = mime_type.split('/', 1)
        
        with open(file_path, 'rb') as file:
            message.add_attachment(file.read(), maintype=mime_type, subtype=mime_subtype, filename=os.path.basename(file_path))
        
        return True

    except Exception as e:
        print(f"❌ Error attaching file {file_path}: {e}")
        return False

def gmail_send_message(to, team_tickets):
    """Send an email with all team tickets attached."""
    if not to or not isinstance(to, str) or '@' not in to:
        print(f"⚠️ Invalid email address: {to}, skipping.")
        return

    body = '''
   <body style="font-family: Arial, sans-serif; padding: 30px; background-color: #f8f9fa; color: #2c3e50;">
    <div style="max-width: 650px; margin: auto; background: white; padding: 25px; border-radius: 10px; box-shadow: 0px 4px 10px rgba(0,0,0,0.1);">
        
        <div style="text-align: center;">
            <img src="https://rhl24q48b4.ufs.sh/f/eNKjnghcoXDWayK2lsPfVSkqDEn4yNLmMc8lgQjzxeH9svIA" alt="VIT Bhopal Logo" width="180">
            <h1 style="color: #d4af37; font-size: 28px;">🏆 Congratulations, Winner! 🏆</h1>
            <h2 style="color: #16a085;">You are a Champion of Advitya 2025</h2>
        </div>

        <div style="text-align: center; padding: 10px;">
            <img src="https://rhl24q48b4.ufs.sh/f/eNKjnghcoXDWL4xs8GClbVWCdvX8w5hNtieuJF4217kryHAR" width="120" style="margin-top: 10px;">
        </div>

        <p style="font-size: 18px; text-align: center;">Dear <strong>Champion</strong>,</p>
        
        <p style="font-size: 8px; text-align: center;">
            We are thrilled to announce that you have <strong>emerged victorious</strong> in <strong>VIT'B GOT Talent</strong>, the grand annual fest of 
            <strong>VIT Bhopal University</strong>! Your talent, dedication, and enthusiasm have truly set you apart. 🎉
        </p>

        <p style="text-align: center; font-size: 18px; color: #e74c3c;">
            🏅 Your Certificate of Achievement is attached to this email! 🏅
        </p>

        <div style="background: #fbeec1; padding: 15px; border-radius: 8px; margin-top: 20px;">
            <h2 style="color: #2c3e50; text-align: center;">🏆 Your Achievements 🏆</h2>
            <ul style="list-style: none; padding: 0; text-align: center; font-size: 16px;">
                <li>✨ Outstanding Performance in Your Category</li>
                <li>🚀 Demonstrated Excellence and Passion</li>
                <li>🎭 Unforgettable Presence in Advitya 2025</li>
            </ul>
        </div>

        <h2 style="color: #16a085; text-align: center; margin-top: 25px;">🎊 Special Winner Rewards! 🎊</h2>
        <ul style="font-size: 16px; padding: 0 20px;">
            <li>📸 Feature on our official social media pages! (Tag us in your winning moments)</li>
            <li>💼 Feature on our clubs website!</li>
            <li>🎁 Exclusive entry to upcoming tech events & fests heavy discounts</li>
        </ul>

        <p style="text-align: center; font-size: 16px;">To claim your winner's perks, <strong>share your experience</strong> on social media and tag us!</p>

        <div style="text-align: center; margin-top: 20px;">
            <a href="https://www.instagram.com/linpack_club_vit_bhopal/" 
               style="background: #e74c3c; color: white; padding: 12px 25px; font-size: 16px; text-decoration: none; border-radius: 5px;">
                📸 Share Your Victory!
            </a>
        </div>

        <p style="text-align: center; margin-top: 30px; font-size: 16px;">We are proud of you and can't wait to see you shine in future events! 🌟</p>

        <p style="text-align: center; font-size: 18px;"><strong>Keep Winning, Keep Inspiring! 💫</strong></p>

        <p style="text-align: center; font-size: 16px;"><strong>Warm Regards,</strong><br>The Linpack Club Team</p>
    </div>

    <div style="text-align: center; margin-top: 20px; padding-top: 10px; border-top: 1px solid #ccc;">
        <p>📢 Stay Connected:</p>
        <p>
            <a href="https://www.linkedin.com/company/linpack-club-vit-bhopal-university">LinkedIn</a> |
            <a href="https://www.instagram.com/linpack_club_vit_bhopal/">Instagram</a> |
            <a href="https://chat.whatsapp.com/BIXNysCFyysGoFOVo3d3eI">WhatsApp</a> |
            <a href="https://linpack.vercel.app">Website</a>
        </p>
        <p>📩 Contact us: linpack@vitbhopal.ac.in</p>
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
        message["Subject"] = "Linpack Club Event Details & Tickets"

        # Attach team tickets
        for ticket in team_tickets:
            attach_file(message, ticket)

        # Encode and send message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {"raw": encoded_message}
        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        
        print(f'✅ Email sent to {to}, Message Id: {send_message["id"]}')
    
    except HttpError as error:
        print(f"❌ Error sending email to {to}: {error}")

try:
    data = pd.read_csv("data3.csv", encoding='utf-8')
except Exception as e:
    print(f"❌ Error reading CSV file: {e}")
    exit(1)

email_tickets = {}

for _, row in data.iterrows():
    team_email = row.get("Email Address", "").strip()
    if not team_email or '@' not in team_email:
        print(f"⚠️ Skipping invalid email: {team_email}")
        continue

    team_tickets = []
    for i in range(1, 5):
        reg_col = f"Registration Number of Member {i}"
        if reg_col in row and not pd.isna(row[reg_col]):
            registration_number = str(row[reg_col]).strip()
            ticket_filename = f"event_tickets2/{registration_number}.png"
            if os.path.exists(ticket_filename):
                team_tickets.append(ticket_filename)
    
    if team_tickets:
        email_tickets[team_email] = team_tickets
    else:
        print(f"⚠️ No tickets found for {team_email}, skipping email.")

# Send emails to each team
for email, tickets in email_tickets.items():
    gmail_send_message(email, tickets)
