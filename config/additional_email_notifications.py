from config.general import LOGO_PATH, SENDER_EMAIL
import sys
import base64
from subprocess import Popen, PIPE

# Stores additional email notification classes to be used in the application

class AdditionalEmailNotifications:
    """
    A class to hold additional email notification classes.
    This can be extended to include more notification types as needed.
    """

    @staticmethod
    def DownloadPass_JobFailed(fastq_paths = str, requester = str, jobid = str):
        
        fastq_links = "\n".join([f"<li><a href='https://webfs{path.strip()}'>https://webfs{path.strip()}</a></li>" for path in str(fastq_paths).split(",")])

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
            <p>BioTools have finished downloading your data but failed for further analysis: {jobid}</p>
            </br>
            <p>Your FASTQ files have been downloaded and can be accessed from the links below:</p>
            <ul>
                {fastq_links}
            </ul>
            </br>
            <p>We apologize for the inconvenience. CompBio is lookling into the issue and will reach out if needed!</p>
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

        with open(LOGO_PATH, 'rb') as image_file:
            encoded_image = base64.b64encode(image_file.read()).decode('utf-8')

            # Create the email headers and body
            email_content = f"""From: {SENDER_EMAIL}
To: {requester}@stowers.org
CC: {SENDER_EMAIL}
Subject: BioTools {jobid} Public NGS FASTQ download completed!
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
        process = Popen([sendmail_path, "-f", SENDER_EMAIL, "-t", "-oi"], stdin=PIPE)

        # Write the email content to the subprocess
        stdout, stderr = process.communicate(email_content.encode('utf-8'))
        # Check if there's any error
        if process.returncode != 0:
            print(f"Sendmail failed with error: {stderr.decode('utf-8')}")
            return False
        return True
        
