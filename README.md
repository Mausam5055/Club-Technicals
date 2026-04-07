<div align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Badge"/>
  <img src="https://img.shields.io/badge/Gmail_API-EA4335?style=for-the-badge&logo=gmail&logoColor=white" alt="Gmail API Badge"/>
  <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas Badge"/>
  <img src="https://img.shields.io/badge/Pillow-yellow?style=for-the-badge&logo=python&logoColor=black" alt="Pillow Badge"/>
</div>

# 🚀 Organization Automation Toolkit

Welcome to the **Organization Automation Toolkit** repository ! This project contains a collection of Python-based automation scripts used by the Organization at VIT Bhopal University. It aims to streamline operations such as generating personalized event passes, producing customized certificates, and conducting bulk email campaigns through SMTP and the Gmail API.

> **💡 GitHub "About" Description (Copy & Paste for Repo Settings):**  
> *A comprehensive Python automation toolkit used by the Organization (VIT Bhopal University) to programmatically generate event passes, produce customized certificates, and streamline bulk email campaigns using the Gmail API & SMTP.*

---

## ✨ Features

- **Automated Certificate & Pass Generation**: Add dynamic names, QR codes, and styles directly onto template images (using `Pillow`).
- **Bulk Email Service**: Quickly dispatch emails using CSV mailing lists via Gmail SMTP and Google Workspace API.
- **Dynamic HTML Templates**: Integrate personalized dynamic HTML email bodies for a premium feel.
- **Document Attachments**: Efficiently zip, extract, and auto-attach specific PDF documents/tickets matching registration numbers.
- **User-Friendly Execution**: Built with standard libraries like `pandas` preventing manual data-entry redundancies.

---

## 📂 File Structure & Details

Here is a quick overview of what each primary module does.

| File Name          | Description & Purpose |
|--------------------|-----------------------|
| `app.py`           | Main automation entry for sending out appointment letters/invitations. It reads a CSV (`data3.csv`), extracts PDFs from a ZIP file (`AL.zip`), modifies an HTML email template, and leverages SMTP to send bulk emails. |
| `eventpass.py`     | Employs the `Pillow` (PIL) library to programmatically generate event tickets/certificates by overlaying names and designated QR codes against a base template. |
| `send_email.py`    | Integrates Google's `gmail.send` API pipeline. It automatically negotiates `token.json` creation via OAuth 2.0 and securely distributes customized, HTML-rich emails. |
| `latent.py`        | Specialized distribution script for the "Advitya 2025" event. Groups up registrations per team from a CSV (`data3.csv`) and mails unified batched tickets. |
| `matverse.py` / `matverseOd.py` | Distributes participation certificates for hackathons/events. Uses the Gmail API and processes lists accommodating up to 4 team members. |
| `emailpass.py`     | Sends specialized participation certificates (`certificates2/`) mapped through Pandas dataframes. (Includes various iterations like `emailpass2.py` and copies). |
| `recruitment.py`   | Image utility script that strategically overlays specific QR codes onto applicants' generated image passes/cards (`output_images`). |

### Other Supporting Files & Directories

| Asset Type | Names / Folders | Description |
|-----------|------------------|-------------|
| **GUI & UI** | `Automate-Image/eventpass_gui.py` | Contains a Graphical User Interface wrapper (GUI) for the ticket/pass creation process instead of terminal execution. |
| **Datasets** | `data.csv`, `datas csv/`, `Barcode ID Data - Sheet1.csv` | CSV/JSON data pools parsing participant info like Registration IDs, Names, Teams, and Emails. |
| **Fonts** | `ArchivoBlack-Regular.ttf`, `Lora,Montserrat/` | Specialized TrueType fonts mapped inside script logic allowing aesthetic rendering on digital certificates. |
| **Credentials** | `token.json` | An OAuth2 credentials placeholder used continuously by the Python Gmail API integration. *(Note: Keep strictly private).* |
| **Templates** | `template/`, `Automate Gmail/...` | Repositories holding static pre-designed HTML bodies and legacy resources for appointment letters. |
| **Archives/Images**| `ticket.png`, `clubTechnicals.zip` | Example graphics, base certificates, and compressed data subsets invoked dynamically by the code. |
| **Dev / Backup** | `bakchodi/`, `new-send-email.py` | Development testing, temporary junk storage, and iterative backend scripts under active review. |

---

## ⚙️ Prerequisites

To run these automation scripts successfully, you need:

1. **Python 3.8+** installed on your system.
2. A required list of libraries. To install them, run:
   ```bash
   pip install pandas google-api-python-client google-auth-httplib2 google-auth-oauthlib pillow
   ```
3. A verified **Google Cloud Console Project**:
   - Ensure the **Gmail API** is thoroughly enabled.
   - You must have OAuth 2.0 Credentials (Client ID) exported physically as a `credentials.json` file inside the root directory.

---

## 🛠 Installation & Usage Environment

### 1. Handling Event Passes & Certificates
If you need to generate tickets containing QR codes:
- Populate your `QR_FOLDER` directory locally.
- Adjust the code in `eventpass.py` configuring the proper string mapping to the `.png` template and output `certificates/`.
- Run the code:
  ```bash
  python eventpass.py
  ```

### 2. Standard SMTP Dispatch (e.g., Appointment Letters)
If you wish to send emails using standard Google SMTP (App Passwords):
- Change `EMAIL_ADDRESS` and `EMAIL_PASSWORD` inside `app.py`. *(Make sure your Gmail account has 'App Passwords' actively configured under 2FA settings).*
- Ensure that you have mapped the required dataset e.g. `data3.csv` and an HTML template.
- Run the code:
  ```bash
  python app.py
  ```

### 3. API Driven Operations (Event Details & Specific Team Dispatch)
Whenever you want to utilize the OAuth 2.0 framework representing the Organization interface (`latent.py`, `send_email.py`, etc.):
- Ensure `credentials.json` lies faithfully within the directory.
- For first-time execution, logging via a browser popup acts iteratively to generate `token.json`.
- Execute the script according to the event: 
  ```bash
  python latent.py
  ```

---

## ⚠️ Security Notes & Best Practices

- **Avoid credential leaks**: **Never** upload, commit, or share files like `credentials.json` and `token.json`. Always add them natively to your `.gitignore`.
- **Throttling & Restrictions**: Keep Google SMTP restrictions (500-2,000 limits a day optionally scaled by Workspace permissions) in mind while mapping large participant lists.

<hr>

<p align="center">
  Built passionately for the <strong>Organization | VIT Bhopal University</strong>. Let's Automate! 🌐 
</p>
