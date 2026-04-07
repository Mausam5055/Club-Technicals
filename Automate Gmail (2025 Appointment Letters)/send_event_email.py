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

# Load HTML template
def load_html_template(template_path):
    with open(template_path, 'r', encoding='utf-8') as file:
        return file.read()

# Function to send email via Gmail API with CC support
def send_event_email(to_email, cc_emails=None):
    creds = get_credentials()
    try:
        service = build("gmail", "v1", credentials=creds)
        message = EmailMessage()

        # Load the HTML template
        body = load_html_template("event_template.html")
        
        message.add_alternative(body, subtype="html")
        message["To"] = to_email
        message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
        message["Subject"] = "LINPACK Club Presents: Draft to Direction — A LaTeX × Cloud Career Journey"
        
        # Add CC if provided
        if cc_emails and cc_emails.strip():
            message["Cc"] = cc_emails
            print(f"CC: {cc_emails}")

        # Encode and send the message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {"raw": encoded_message}
        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        print(f'Email sent successfully to {to_email}. Message Id: {send_message["id"]}')
        return True
    except HttpError as error:
        print(f"An error occurred while sending to {to_email}: {error}")
        return False

# Main function
def main():
    print("Starting event email automation...")
    
    try:
        # Read email list from CSV
        df = pd.read_csv("email.csv", encoding='utf-8')
        print(f"Found {len(df)} email(s) to send")
        
        success_count = 0
        fail_count = 0
        
        for index, row in df.iterrows():
            email = row["EMAIL"]
            # Get CC emails if the column exists
            cc_emails = row.get("CC", "") if "CC" in df.columns else ""
            
            print(f"\nSending email {index + 1}/{len(df)} to {email}...")
            
            if send_event_email(email, cc_emails):
                success_count += 1
            else:
                fail_count += 1
        
        print(f"\n{'='*50}")
        print(f"Email sending completed!")
        print(f"Successfully sent: {success_count}")
        print(f"Failed: {fail_count}")
        print(f"{'='*50}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        print(traceback.format_exc())

if __name__ == "__main__":
    main()
