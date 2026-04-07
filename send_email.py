import os
import base64
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import mimetypes
from googleapiclient.errors import HttpError
import sys
import pathlib

# Define the scope for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

# Function to get Google API credentials
def get_credentials(credentials_path=None):
    creds = None
    
    # Look for token first
    token_paths = [
        'token.json',
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'token.json'),
        os.path.join(os.path.expanduser('~'), 'token.json')
    ]
    
    for token_path in token_paths:
        if os.path.exists(token_path):
            try:
                creds = Credentials.from_authorized_user_file(token_path)
                print(f"Using token from: {token_path}")
                break
            except Exception:
                continue
    
    # If no valid credentials are found, try to create them
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                print(f"Error refreshing credentials: {e}")
        else:
            # Define possible credential file locations
            credential_paths = []
            
            # If custom path is provided, try it first
            if credentials_path:
                credential_paths.append(credentials_path)
            
            # Add common locations
            credential_paths.extend([
                'credentials.json',
                os.path.join(os.path.dirname(os.path.abspath(__file__)), 'credentials.json'),
                os.path.join(os.path.expanduser('~'), 'credentials.json'),
                # Add Automate Gmail folder as another possible location
                os.path.join(os.path.dirname(os.path.abspath(__file__)), 
                             'Automate Gmail (2025 Appointment Letters)', 'credentials.json')
            ])
            
            # Try each path until we find valid credentials
            for path in credential_paths:
                if os.path.exists(path):
                    try:
                        print(f"Found credentials at: {path}")
                        flow = InstalledAppFlow.from_client_secrets_file(path, SCOPES)
                        creds = flow.run_local_server(port=0)
                        
                        # Save the token for future use
                        token_save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'token.json')
                        with open(token_save_path, 'w') as token:
                            token.write(creds.to_json())
                            print(f"Token saved to: {token_save_path}")
                        break
                    except Exception as e:
                        print(f"Error with credentials at {path}: {e}")
                        continue
            else:
                print("\nERROR: Could not find valid credentials.json file.")
                print("Please ensure you have a valid credentials.json file from Google Cloud Console.")
                print("The file should be placed in one of these locations:")
                for path in credential_paths:
                    print(f"  - {path}")
                print("\nTo obtain credentials.json:")
                print("1. Go to https://console.cloud.google.com/")
                print("2. Create a project and enable Gmail API")
                print("3. Create OAuth 2.0 Client ID credentials")
                print("4. Download the credentials as JSON")
                print("5. Rename it to credentials.json and place it in this directory")
                sys.exit(1)
    
    return creds

# Load HTML template
def load_html_template(template_path):
    try:
        with open(template_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        print(f"ERROR: Template file not found at: {template_path}")
        print("Please check the path and try again.")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR loading template: {e}")
        sys.exit(1)

# Function to send email via Gmail API
def send_email(to_email, subject="Dataverse Art Festival Invitation", template_path="dataverse_template.html", 
               credentials_path=None):
    creds = get_credentials(credentials_path)
    try:
        service = build("gmail", "v1", credentials=creds)
        message = EmailMessage()

        # Load the HTML template
        body_template = load_html_template(template_path)
        
        message.add_alternative(body_template, subtype="html")
        message["To"] = to_email
        message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
        message["Subject"] = subject

        # Encode and send the message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {"raw": encoded_message}
        
        print("Sending email...")
        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        print(f'Message Id: {send_message["id"]}')
        print(f'Email sent successfully to {to_email}!')
        return True
    except HttpError as error:
        print(f"An API error occurred: {error}")
        return False
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return False

# Main function to run the email sending process
def main():
    print("Simple Email Sender")
    print("===================")
    
    # Get recipient email address
    to_email = input("Enter recipient email address: ")
    
    # Get email subject (optional)
    subject = input("Enter email subject (or press Enter for default): ")
    if not subject:
        subject = "Dataverse Art Festival Invitation"
    
    # Get template path (optional)
    template_path = input("Enter HTML template path (or press Enter for default): ")
    if not template_path:
        template_path = "dataverse_template.html"
        
        # Check if default template exists in common locations
        common_template_paths = [
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataverse_template.html"),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "template", "dataverse_template.html")
        ]
        
        for path in common_template_paths:
            if os.path.exists(path):
                template_path = path
                print(f"Found template at: {template_path}")
                break
    
    # Get credentials path (optional)
    credentials_path = input("Enter credentials.json path (or press Enter for default): ")
    
    # Confirm sending
    print(f"\nReady to send email to: {to_email}")
    print(f"Subject: {subject}")
    print(f"Using template: {template_path}")
    
    confirm = input("\nSend email? (y/n): ")
    if confirm.lower() == 'y':
        send_email(to_email, subject, template_path, credentials_path)
    else:
        print("Email sending canceled.")

if __name__ == "__main__":
    main()
