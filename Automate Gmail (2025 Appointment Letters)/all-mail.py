import pandas as pd
import os
import base64
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import mimetypes
from googleapiclient.errors import HttpError

# Define the scope for Gmail API
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

# Track emails that have been sent to prevent duplicates
sent_emails = set()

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

# Load HTML templates
def load_html_template(template_path):
    with open(template_path, 'r', encoding='utf-8') as file:
        return file.read()

# Function to send email via Gmail API
def gmail_send_message(to, name, regno, department, position=None, template_path="design.html"):
    # Check if this email has already been sent
    email_key = f"{to}:{template_path}"
    if email_key in sent_emails:
        print(f"Email to {to} with template {template_path} already sent. Skipping.")
        return False
    
    creds = get_credentials()
    try:
        service = build("gmail", "v1", credentials=creds)
        message = EmailMessage()

        # Load the appropriate HTML template
        body_template = load_html_template(template_path)
        
        # Replace placeholders in the template
        body = body_template.replace("%%NAME%%", name).replace("%%DEPARTMENT%%", department)
        
        # Handle position placeholder if it exists in the template and position is provided
        if position and "%%POSITION%%" in body:
            body = body.replace("%%POSITION%%", position)
        
        message.add_alternative(body, subtype="html")
        message["To"] = to
        message["From"] = "LinPack Club <linpack@vitbhopal.ac.in>"
        message["Subject"] = "Congratulations! Welcome to the Linpack Club.."

        # Attachment: Appointment letter (PDF)
        appointment_filename = f"Appointment Letters/{regno}.pdf"

        # Check if appointment letter exists
        if os.path.exists(appointment_filename):
            type_subtype, _ = mimetypes.guess_type(appointment_filename)
            maintype, subtype = type_subtype.split("/")
            with open(appointment_filename, "rb") as file:
                message.add_attachment(file.read(), maintype, subtype, filename=os.path.basename(appointment_filename))
        else:
            print(f"Appointment letter for {regno} not found at: {appointment_filename}")

        # Encode and send the message
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        create_message = {"raw": encoded_message}
        send_message = service.users().messages().send(userId="me", body=create_message).execute()
        print(f'Message Id: {send_message["id"]}')
        
        # Mark this email as sent
        sent_emails.add(email_key)
        return True
    except HttpError as error:
        print(f"An error occurred: {error}")
        return False

# Process data from data.csv (using design2.html template)
def process_data_csv():
    try:
        data = pd.read_csv("data.csv", encoding='utf-8')
        print(f"Processing {len(data)} records from data.csv using design2.html template")
        
        # Debug: Print column names to verify
        print(f"Available columns in data.csv: {data.columns.tolist()}")
        
        for i, row in data.iterrows():
            # Check if required columns exist
            required_columns = ["NAME", "REGNO", "DEPARTMENT", "EMAIL"]
            missing_columns = [col for col in required_columns if col not in row.index]
            
            if missing_columns:
                print(f"Record {i+1}: Missing required columns: {', '.join(missing_columns)}. Skipping this record.")
                continue
                
            name = row["NAME"]
            regno = row["REGNO"]
            department = row["DEPARTMENT"]
            email = row["EMAIL"]
            
            success = gmail_send_message(
                to=email,
                name=name,
                regno=regno,
                department=department,
                template_path="design2.html"
            )
            
            if success:
                print(f"Email sent to {name} ({email}) using design2.html template")
            else:
                print(f"Failed to send email to {name} ({email})")
    except Exception as e:
        print(f"Error processing data.csv: {str(e)}")
        import traceback
        print(traceback.format_exc())

# Process data from data1.csv (using design.html template)
def process_data1_csv():
    try:
        data = pd.read_csv("data1.csv", encoding='utf-8')
        print(f"Processing {len(data)} records from data1.csv using design.html template")
        
        # Debug: Print column names to verify
        print(f"Available columns in data1.csv: {data.columns.tolist()}")
        
        for i, row in data.iterrows():
            # Check if required columns exist
            required_columns = ["NAME", "REGNO", "DEPARTMENT", "POSITION", "EMAIL"]
            missing_columns = [col for col in required_columns if col not in row.index]
            
            if missing_columns:
                print(f"Record {i+1}: Missing required columns: {', '.join(missing_columns)}. Skipping this record.")
                continue
                
            name = row["NAME"]
            regno = row["REGNO"]
            department = row["DEPARTMENT"]
            position = row["POSITION"]
            email = row["EMAIL"]
            
            success = gmail_send_message(
                to=email,
                name=name,
                regno=regno,
                department=department,
                position=position,
                template_path="design.html"
            )
            
            if success:
                print(f"Email sent to {name} ({email}) using design.html template")
            else:
                print(f"Failed to send email to {name} ({email})")
    except Exception as e:
        print(f"Error processing data1.csv: {str(e)}")
        import traceback
        print(traceback.format_exc())

# Process data from datas.csv (using design3.html template for promotions)
def process_datas_csv():
    try:
        data = pd.read_csv("datas.csv", encoding='utf-8')
        print(f"Processing {len(data)} records from datas.csv using design3.html template (Promotion emails)")
        
        # Debug: Print column names to verify
        print(f"Available columns in datas.csv: {data.columns.tolist()}")
        
        for i, row in data.iterrows():
            # Check if required columns exist
            required_columns = ["NAME", "REGNO", "POSITION", "EMAIL"]
            missing_columns = [col for col in required_columns if col not in row.index]
            
            if missing_columns:
                print(f"Record {i+1}: Missing required columns: {', '.join(missing_columns)}. Skipping this record.")
                continue
                
            name = row["NAME"]
            regno = row["REGNO"]
            position = row["POSITION"]
            email = row["EMAIL"]
            # Set a default department or you can add DEPARTMENT column to datas.csv
            department = "LinPack Club"
            
            success = gmail_send_message(
                to=email,
                name=name,
                regno=regno,
                department=department,
                position=position,
                template_path="design3.html"
            )
            
            if success:
                print(f"Promotion email sent to {name} ({email}) for position: {position}")
            else:
                print(f"Failed to send promotion email to {name} ({email})")
    except Exception as e:
        print(f"Error processing datas.csv: {str(e)}")
        import traceback
        print(traceback.format_exc())

# Main function to run the email sending process
def main():
    print("Starting email automation process...")
    
    # Process all CSV files
    process_data_csv()
    process_data1_csv()
    process_datas_csv()  # Add promotion emails
    
    print("Email automation process completed!")

# Run the main function only once
if __name__ == "__main__":
    main()
