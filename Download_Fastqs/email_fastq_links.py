import sys
import base64
import argparse
from subprocess import Popen, PIPE

class EMAIL_LINKS:
    def __init__(self, fastq_paths = str, requester = str, jobid = str):
        self.fastq_paths = fastq_paths
        self.requester = requester
        self.jobid = jobid

    def generate_email_body(self, image_path, sender_email):

        fastq_links = "\n".join([f"<li><a href='https://webfs{path.strip()}'>https://webfs{path.strip()}</a></li>" for path in str(self.fastq_paths).split(",")])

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
            <p>BioTools have finished the processing of your submission: {self.jobid}</p>
            </br>
            <p>Your FASTQ files have been downloaded and can be accessed from the links below:</p>
            <ul>
                {fastq_links}
            </ul>
            </br>
            <p>Please contact HelpCompBio@stowers.org with any questions :D </p>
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
To: {self.requester}@stowers.org
CC: {sender_email}
Subject: BioTools {self.jobid} Public NGS FASTQ download completed!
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
        process = Popen([sendmail_path, "-f", sender_email, "-t", "-oi"], stdin=PIPE)

            # Write the email content to the subprocess
        stdout, stderr = process.communicate(email_content.encode('utf-8'))
            # Check if there's any error
        if process.returncode != 0:
            print(f"Sendmail failed with error: {stderr.decode('utf-8')}")
        


biotools_logo_path = '/n/core/Bioinformatics/analysis/CompBio/boweny/nf-Pipeline/robopubdata/Scundo_roboPub/assets/logo/BioTools_transparent_PData.png'
sender_email = "bioinfo@stowers.org"

if __name__ == "__main__":
    argument_parser = argparse.ArgumentParser(description="Generate email links for FASTQ files.")
    argument_parser.add_argument("--fastq_paths", required=True, help="Comma-separated list of FASTQ file directories (full path needed).")
    argument_parser.add_argument("--requester", required=True, help="Email address to send the links to.")
    argument_parser.add_argument("--jobid", required=True, help="Job ID for the analysis.")
    args = argument_parser.parse_args()

    email_links = EMAIL_LINKS(args.fastq_paths, args.requester, args.jobid)
    email_links.generate_email_body(biotools_logo_path, sender_email)