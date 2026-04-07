import pandas as pd
import os
import base64
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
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

# Function to send reminder email
def send_reminder_email(to_email, cc_emails=None):
    creds = get_credentials()
    try:
        service = build("gmail", "v1", credentials=creds)
        message = EmailMessage()

        # HTML email body
        body = """
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }
                .container {
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }
                .header {
                    background-color: #4CAF50;
                    color: white;
                    padding: 15px;
                    text-align: center;
                    border-radius: 5px;
                }
                .content {
                    padding: 20px 0;
                }
                .highlight {
                    background-color: #fff3cd;
                    padding: 15px;
                    border-left: 4px solid #ffc107;
                    margin: 15px 0;
                }
                .whatsapp-link {
                    background-color: #25D366;
                    color: white;
                    padding: 12px 24px;
                    text-decoration: none;
                    border-radius: 5px;
                    display: inline-block;
                    margin: 10px 0;
                    font-weight: bold;
                }
                .footer {
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    color: #666;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>📢 Event Reminder</h2>
                </div>
                
                <div class="content">
                    <p>Dear Participant,</p>
                    
                    <p>This is a reminder that the <strong>"Draft to Direction – A LaTeX × Cloud Career Journey"</strong> session will be held <strong>today at 12:00 PM</strong>.</p>
                    
                    <div class="highlight">
                        <p><strong>📌 Important:</strong> To receive the <strong>Google Meet joining link and live updates</strong>, please ensure that you have joined the official WhatsApp group using the link below:</p>
                    </div>
                    
                    <p style="text-align: center;">
                        <a href="https://chat.whatsapp.com/LLOsr4dew6zJYwUpLKsD23" class="whatsapp-link">
                            👉 Join WhatsApp Group
                        </a>
                    </p>
                    
                    <p style="text-align: center; color: #666; font-size: 14px;">
                        <em>The meeting link will be shared exclusively in the WhatsApp group at 12:00 PM.</em>
                    </p>
                    
                    <p>If you have already joined the WhatsApp group, kindly <strong>ignore this email</strong>.</p>
                    
                    <p>Thank you for registering. We look forward to your participation.</p>
                </div>
                
                <div class="footer">
                    <p>Warm regards,<br>
                    <strong>Team LINPACK Club</strong></p>
                </div>
            </div>
        </body>
        </html>
        """
        
        message.add_alternative(body, subtype="html")
        message["To"] = to_email
        message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
        message["Subject"] = "⏰ Reminder: Draft to Direction Session Today at 12:00 PM"
        
        # Add CC if provided
        if cc_emails and cc_emails.strip():
            message["Cc"] = cc_emails
            print(f"CC: {cc_emails}")

        # Encode and send the message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {"raw": encoded_message}
        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        print(f'Reminder email sent successfully to {to_email}. Message Id: {send_message["id"]}')
        return True
    except HttpError as error:
        print(f"An error occurred while sending to {to_email}: {error}")
        return False

# Main function
def main():
    print("Starting reminder email automation...")
    print("="*50)
    
    try:
        # Read email list from CSV
        csv_file = "new-emails.csv"  # Change this to your CSV file name
        df = pd.read_csv(csv_file, encoding='utf-8')
        print(f"Found {len(df)} email(s) to send")
        print("="*50)
        
        success_count = 0
        fail_count = 0
        
        for index, row in df.iterrows():
            # Handle both 'email' and 'EMAIL' column names
            email = row.get("email") or row.get("EMAIL")
            # Get CC emails if the column exists
            cc_emails = row.get("CC", "") or row.get("cc", "")
            
            print(f"\n[{index + 1}/{len(df)}] Sending reminder to {email}...")
            
            if send_reminder_email(email, cc_emails):
                success_count += 1
            else:
                fail_count += 1
        
        print(f"\n{'='*50}")
        print(f"📊 Email Sending Summary")
        print(f"{'='*50}")
        print(f"✅ Successfully sent: {success_count}")
        print(f"❌ Failed: {fail_count}")
        print(f"📧 Total: {len(df)}")
        print(f"{'='*50}")
        
    except FileNotFoundError:
        print(f"❌ Error: CSV file not found. Please make sure the file exists.")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        print(traceback.format_exc())

if __name__ == "__main__":
    main()
