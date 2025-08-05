import os
import smtplib
import pandas as pd
import re
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# -----------------------
EMAIL_ADDRESS = "noreply.darion@gmail.com"
EMAIL_PASSWORD = "vjwm gmdi rddk laba"  # Gmail App Password
# -----------------------

# Paths
cert_folder = "renamed_certificates"
excel_path = "hacathon-1 certificates list.xlsx"
log_file = "email_log.txt"

# Validate email format
def is_valid_email(email):
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", email))

# Load Excel without headers and rename columns
df = pd.read_excel(excel_path, header=None)
df.columns = ['Student Name', 'Email']

# Smart column matching (in case names change)
name_col_matches = [col for col in df.columns if 'name' in col.lower()]
email_col_matches = [col for col in df.columns if 'mail' in col.lower()]

if not name_col_matches or not email_col_matches:
    print("❌ Could not detect 'name' or 'email' columns in the Excel file.")
    print("🧾 Found columns:")
    for col in df.columns:
        print(f"   - '{col}'")
    exit(1)

name_col = name_col_matches[0]
email_col = email_col_matches[0]

# Build cert file map
available_certs = {}
for f in os.listdir(cert_folder):
    if f.endswith(".pdf"):
        normalized = f.lower().replace(" ", "").replace(".pdf", "")
        available_certs[normalized] = f

# Set up Gmail SMTP
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)

# Begin sending
with open(log_file, "w", encoding="utf-8") as log:
    for _, row in df.iterrows():
        name = str(row[name_col]).strip()
        email = str(row[email_col]).strip()

        # Sanitize and auto-correct email
        email = re.sub(r'\s+', '', email).lower()
        email = email.replace('gmailcom', 'gmail.com').replace('gmsil.com', 'gmail.com').replace('gmail com', 'gmail.com')

        # Validate email
        if pd.isna(email) or not is_valid_email(email):
            log.write(f"❌ Skipped invalid email: {email} (bad format)\n")
            print(f"❌ Skipped invalid email: {email} (bad format)")
            continue

        normalized_name = name.lower().replace(" ", "")
        cert_filename = available_certs.get(normalized_name)

        # Try fallback match using first name
        if not cert_filename:
            first_name = normalized_name.split()[0]
            for key in available_certs:
                if first_name in key:
                    cert_filename = available_certs[key]
                    break

        if not cert_filename:
            log.write(f"⚠️ Certificate not found for {name}\n")
            print(f"⚠️ Certificate not found for {name}")
            continue

        cert_path = os.path.join(cert_folder, cert_filename)

        try:
            # Compose email
            subject = "Your Certificate from Face Expression Detector Hackathon 2025"
            body = f"""Hello {name},

Congratulations on participating in the Face Expression Detector Hackathon 2025, hosted by Team Darion!

Your creativity, teamwork, and curiosity brought AI to life — and we were blown away by your efforts. 
Whether you reached Level 3 or all the way to Level 10, you’ve taken a powerful step into the future of emotion-aware technology.
Please find your Certificate of Participation attached to this email. Let it remind you that you are capable of building meaningful, human-centered tech.

Never stop building. Never stop imagining. The world needs what you're capable of.

With pride and appreciation,  
Team Darion  
darion.in
"""

            msg = MIMEMultipart()
            msg['From'] = EMAIL_ADDRESS
            msg['To'] = email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            # Attach certificate
            with open(cert_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename="{cert_filename}"')
                msg.attach(part)

            server.send_message(msg)
            log.write(f"✅ Sent to {email} ({name}) with file {cert_filename}\n")
            print(f"✅ Sent to {email} ({name}) with file {cert_filename}")
            time.sleep(3)

        except Exception as e:
            log.write(f"❌ Failed to send to {email} ({name}): {e}\n")
            print(f"❌ Failed to send to {email} ({name}): {e}")
            continue  # Important to keep the loop running!

server.quit()
print("\n✅ All emails processed. Check email_log.txt for summary.")
