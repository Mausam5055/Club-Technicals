import pandas as pd
import smtplib
import zipfile
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# === CONFIG ===
EMAIL_ADDRESS = "ayush20039939@gmail.com"
EMAIL_PASSWORD = "qluw woyl lknz mmcg" 
CSV_FILE = "data3.csv"
ZIP_FILE = "AL.zip"
HTML_TEMPLATE_FILE = "design2.html"

# === Load CSV ===
df = pd.read_csv(CSV_FILE)
df.columns = df.columns.str.strip()

# === Load HTML Template ===
with open(HTML_TEMPLATE_FILE, "r", encoding="utf-8") as f:
    html_template = f.read()

# === Extract PDFs from ZIP to temp folder ===
temp_folder = "temp_pdfs"
os.makedirs(temp_folder, exist_ok=True)
with zipfile.ZipFile(ZIP_FILE, 'r') as zip_ref:
    zip_ref.extractall(temp_folder)

# === SMTP Setup ===
server = smtplib.SMTP("smtp.gmail.com", 587)
server.starttls()
server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

for _, row in df.iterrows():
    name = row["NAME"].strip()
    regno = row["REGNO"].strip()
    department = row["DEPARTMENT"].strip()
    position = row["POSITION"].strip()
    to_email = row["EMAIL"].strip()

    if not os.path.exists(f"{temp_folder}/{regno}.pdf"):
        print(f"⚠️ Missing PDF for {name} ({regno})")
        continue

    # === Personalize HTML ===
    body_html = (
        html_template
        .replace("%%NAME%%", name)
        .replace("%%POSITION%%", position)
        .replace("%%DEPARTMENT%%", department)
    )

    # === Create Email ===
    msg = MIMEMultipart()
    msg["Subject"] = "Welcome to Linpack Club!"
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email

    # Attach HTML body
    msg.attach(MIMEText(body_html, "html"))

    # Attach PDF
    with open(f"{temp_folder}/{regno}.pdf", "rb") as pdf_file:
        pdf_attachment = MIMEBase("application", "octet-stream")
        pdf_attachment.set_payload(pdf_file.read())
        encoders.encode_base64(pdf_attachment)
        pdf_attachment.add_header("Content-Disposition", f"attachment; filename={regno}.pdf")
        msg.attach(pdf_attachment)

    # Send Email
    server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
    print(f"✅ Sent to {name} ({to_email})")

server.quit()
