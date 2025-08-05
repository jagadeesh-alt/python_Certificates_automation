import os
import fitz  # PyMuPDF

# Setup folders
input_folder = "ilovepdf_extracted-pages"
output_folder = "renamed_certificates"
skipped_log = "skipped_files.txt"

os.makedirs(output_folder, exist_ok=True)

def extract_participant_name(pdf_path):
    """Extract participant name from the first non-empty line of text."""
    try:
        with fitz.open(pdf_path) as doc:
            text = ""
            for page in doc:
                text += page.get_text()
            lines = [line.strip() for line in text.split("\n") if line.strip()]
            if not lines:
                raise ValueError("No readable text found.")
            return lines[0]
    except Exception as e:
        raise RuntimeError(f"Extraction error: {e}")

def sanitize_filename(name):
    """Clean name for filename use: keep alphanum and dots."""
    return "".join(c for c in name if c.isalnum() or c == '.')

# Reset skipped log file
with open(skipped_log, "w") as f:
    f.write("")

# Counters
total_files = 0
renamed_files = 0

# Start batch renaming
for filename in os.listdir(input_folder):
    if filename.lower().endswith(".pdf"):
        total_files += 1
        input_path = os.path.join(input_folder, filename)

        try:
            participant_name = extract_participant_name(input_path)
            sanitized_name = sanitize_filename(participant_name)

            # Extract unique ID from original filename (e.g., "Certificate-35.pdf" → "35")
            cert_id = os.path.splitext(filename)[0].split("-")[-1]
            new_filename = f"Certificate_{sanitized_name}_{cert_id}.pdf"
            output_path = os.path.join(output_folder, new_filename)

            with open(input_path, "rb") as src, open(output_path, "wb") as dst:
                dst.write(src.read())

            renamed_files += 1
            print(f"✅ Renamed: {filename} → {new_filename}")

        except Exception as e:
            reason = f"{filename} - ❌ Skipped | Reason: {e}"
            print(reason)
            with open(skipped_log, "a") as log:
                log.write(reason + "\n")

# Summary
print("\n🎉 Done!")
print(f"Total PDFs scanned: {total_files}")
print(f"Successfully renamed: {renamed_files}")
print(f"Skipped files (see '{skipped_log}'): {total_files - renamed_files}")
