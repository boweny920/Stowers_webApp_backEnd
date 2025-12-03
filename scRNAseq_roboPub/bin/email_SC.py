#!/usr/bin/env python

import subprocess
import argparse
import base64
import os
import sys
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--receiver_email", required=True, help="Email address of the user to receive the results")
parser.add_argument("--result_link")
parser.add_argument("--jobID", required=True, help="Job ID for the analysis")
parser.add_argument("--sender_email")
parser.add_argument("--logo_image")
parser.add_argument("--metadataSheet", required=True)
args = parser.parse_args()

final_link = args.result_link
receiver_email = args.receiver_email

email_title = f"BioTools {args.jobID} Public NGS data analysis complete!"
sender_email = args.sender_email
subject = f"BioTools {args.jobID} Public NGS data analysis complete!"
image_path = args.logo_image

# First validate the report html leads to somewhere:
report_file = final_link.replace("https://webfs", "")
if not os.path.exists(report_file):
    print(f"Error: The report file {report_file} does not exist. Please check the path.")
    sys.exit(1)

df_metadata = pd.read_csv(args.metadataSheet, dtype=str, sep="\t")
project_ID = df_metadata['study_accession'].unique().tolist()[0]
fastq_dir = f"/n/core/Bioinformatics/PublicData/{str(args.receiver_email).split('@')[0]}_{project_ID}/" # This is pointing to where the fastqs are stored e.g. /n/core/Bioinformatics/PublicData/by2747_PRJNA929041/
if not os.path.exists(fastq_dir):
    print(f"Error: The FASTQ directory {fastq_dir} does not exist. Please check the path.")
    sys.exit(1)
fastq_dir_link = f"https://webfs{fastq_dir}"

# Read the HTML file content
html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
        }}
        .container {{
            max-width: 600px;
            margin: auto;
            padding: 20px;
            border: 1px solid #eaeaea;
            border-radius: 5px;
        }}
        .header {{
            text-align: center;
            padding-bottom: 20px;
        }}
        .content {{
            text-align: center;
            margin-bottom: 20px;
        }}
        .footer {{
            text-align: center;
            padding-top: 20px;
            border-top: 1px solid #eaeaea;
        }}
        .footer img {{
            max-width: 100%;  /* Resize the image to fit the container */
            height: auto;
            width: 300px;    /* Set a fixed width */
        }}

    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Thank you for using BioTools Public NGS Data Analysis!</h1>
        </div>
        <div class="content">
            <p>Please find your Single Cell RNA-Seq analysis results in the link below:</p>
            {final_link}
        </div>
        <div class="content">
            <p>Please find your FASTQ files and metadata table at the following location:</p>
            {fastq_dir_link}
        </div>
        <div class="footer">
            <p>We wish you the best of luck on your scientific journey!</p>
            <p>BioTools Team</p>
            <img src="cid:image1" style="width: 300px; height: auto;" width="300" height="auto">
        </div>
    </div>
</body>
</html>
"""

with open(image_path, 'rb') as image_file:
    encoded_image = base64.b64encode(image_file.read()).decode('utf-8')

# Create the email headers and body
email_content = f"""From: {sender_email}
To: {receiver_email}
CC: {sender_email}
Subject: {subject}
MIME-Version: 1.0
Content-Type: multipart/related; boundary="boundary"

--boundary
Content-Type: text/html; charset=UTF-8
Content-Transfer-Encoding: 7bit

{html_content}

--boundary
Content-Type: image/png
Content-Transfer-Encoding: base64
Content-ID: <image1>

{encoded_image}
--boundary--
"""
    
# Path to the sendmail command
sendmail_path = "/usr/sbin/sendmail"

# Open a subprocess to sendmail
process = subprocess.Popen([sendmail_path, "-f", sender_email, "-t", "-oi"], stdin=subprocess.PIPE)

# Write the email content to the subprocess
process.communicate(email_content.encode('utf-8'))
