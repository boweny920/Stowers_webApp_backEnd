import logging
import os
import sys
from subprocess import check_output, CalledProcessError, STDOUT, call, Popen, PIPE
import base64
from config.general import ADMIN_EMAIL, PATH_ROBO_PUB_RUN, PYTHON_PATH


def system_call(command: list) -> tuple:
    try:
        output = check_output(command, stderr=STDOUT).decode()
        success = True
    except CalledProcessError as e:
        output = e.output.decode()
        success = False
    return output, success


def get_biotools_id(csv_path: str) -> str:
    """
    Get biotools job ID from flowcell path
    """
    biotools_id = os.path.basename(os.path.dirname(csv_path))
    return biotools_id


def check_log(fc_dict: dict, logfile):
    """
    Check log file if order id is already there, don't add if it is
    """
    seen_key = []
    with open(logfile, 'r') as f:
        for line in f:
            for fcid in fc_dict.keys():
                if fcid in line:
                    seen_key.append(fcid)
    fc_dict = {key: val for key, val in fc_dict.items() if key not in seen_key}
    return fc_dict

def get_user_email(csv_path: str) -> str:
    userID = str(os.path.basename(csv_path)).split("_")[0]
    user_email = f"{userID}@stowers.org"
    return user_email

def get_user_name(csv_path: str) -> str:
    userID = str(os.path.basename(csv_path)).split("_")[0]
    return userID

def get_genome_version(csv_path: str) -> str:
    """
    Get genome version from csv path
    """
    genome_version = str(os.path.basename(csv_path)).split("+")[-1].split("=")[0]
    return genome_version

def get_genome_annotation(csv_path: str) -> str:
    """
    Get genome annotation from csv path
    """
    genome_annotation = str(os.path.basename(csv_path)).split("+")[-1].split("=")[-1].replace(".csv", "")
    return genome_annotation

def get_lab_name(csv_path: str) -> str:
    """
    Get lab name from csv path
    """
    labNames_with_underscores = [
        "Graduate_School_Program",
        "Kulesa_Imaging",
        "Li_L",
        "Molecular_Biology_Facility",
        "Sanchez_Alvarado",
        "Tissue_Culture",
    ]
    
    if any(lab in str(os.path.basename(csv_path)) for lab in labNames_with_underscores):
        for lab in labNames_with_underscores:
            if lab in str(os.path.basename(csv_path)):
                return lab
            
    lab_name = str(os.path.basename(csv_path)).split("_")[1]
    return lab_name

def get_analysis_type(csv_path: str) -> str:
    """
    Get analysis type from csv path
    """
    AnalysisType = str(os.path.basename(csv_path)).split("+")[0].split("_")[-1]
    return AnalysisType

def run_start_email(receiver_email, jobid, image_path, sender_email):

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
            <p>BioTools have started the processing of your submission: {jobid}</p>
            <p>The results will be emailed to you shortly.</p>
            <p>Please contact HelpCompBio@stowers.org in the event that your job is not finished within 24 hours.</p>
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
Subject: BioTools {jobid} Public NGS Data analysis Started!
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
        print(f"Start Email process Sendmail failed with error: {stderr.decode('utf-8')}")

def send_error_email(admin_email, sender_email, user_email, jobid):
    """
    Send an error email to the app admin if the job fails.
    """
    
    message = f"""\
From: {sender_email}
To: {admin_email}
Subject: {jobid} BioTools Public NGS Data analysis Failed!

Check log files at: https://webfs/n/core/Bioinformatics/PDataDIY/{jobid}

Remember to also notify the user at {user_email} if necessary!  
"""

    sendmail_path = "/usr/sbin/sendmail"
    process = Popen([sendmail_path, "-f", admin_email, "-t", "-oi"], stdin=PIPE)
    stdout, stderr = process.communicate(message.encode('utf-8'))
    
    if process.returncode != 0:
        print(f"ERROR Sendmail function failed with error: {stderr.decode('utf-8')}")

def new_pipeline_run(logfile, search_name, data_folder, biotools_logo_path, sender_email):

    logging.basicConfig(filename=logfile,
                        level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s',
                        datefmt='%m/%d/%Y %H:%M:%S')

    output, success = system_call([
            "/n/ngs/tools/primary_smk/bin/fd", 
            "-g",
            search_name, data_folder, 
            "-d", "2",
            "--changed-within", "24h", "--threads", "1", 
            "--type", "f"
        ])
    if not success:
            print("fd csv isn't working! Check the code")

    paths = [out for out in output.split("\n") if os.path.dirname(out) != '']
    order_dict = {}
    for path in paths:
        biotools_id = get_biotools_id(path)
        order_dict[biotools_id] = {"order_csv_path" : path} 
    
    order_dict = check_log(order_dict, logfile) # Remove order from dict if it's alraedy in the log file
    
    if len(order_dict) > 0:

        for order in order_dict:
            """
            Need to log the orders to log file before processing
            """
            logging.info(f"Discovered {order} - Order csv path: {order_dict[order]['order_csv_path']}")
        
        for order in order_dict:
            os.chdir(os.path.dirname(order_dict[order]['order_csv_path'])) # Change directory to the order csv path
            receiver_email = get_user_email(order_dict[order]['order_csv_path']) # Get the user email to send emails
            receiver_name = get_user_name(order_dict[order]['order_csv_path']) # Get the user name to send emails
            genome_version = get_genome_version(order_dict[order]['order_csv_path']) # Get genome version from csv path
            genome_annotation = get_genome_annotation(order_dict[order]['order_csv_path'])
            lab = get_lab_name(order_dict[order]['order_csv_path']) # Get lab name from csv path
            analysis_type = get_analysis_type(order_dict[order]['order_csv_path'])
            
            #  --mem 100G --cpus-per-task=30 --time=2-00:00:00  --partition bigmem
            cmd = f"{PYTHON_PATH} {PATH_ROBO_PUB_RUN} \
                    --download_dir {os.path.dirname(order_dict[order]['order_csv_path'])} \
                    --sra_list {order_dict[order]['order_csv_path']} \
                    --lab {lab} \
                    --requester {receiver_name} \
                    --genomeVer {genome_version} \
                    --genomeAnnotation {genome_annotation} \
                    --analysisType {analysis_type} \
                        > /n/core/Bioinformatics/PDataDIY/logs/nextflow_run_logs/{order}.nf.log 2>&1"   

            print(cmd)

            run_start_email(receiver_email, order, biotools_logo_path, sender_email)
            return_code = call(cmd, shell=True, executable="/bin/bash")
            if return_code == 0:
                logging.info(f"PDataDIY Nextflow Pipelines executed successfully {order}")
                print("All Commands executed successfully")
            else:
                print("At least one process failed with exit code", return_code)
                send_error_email(ADMIN_EMAIL, sender_email, receiver_email, order)
                


#Check for BioTools SC runs
file_log = "/n/core/Bioinformatics/PDataDIY/logs/BioTools_PDataDIY_Orders.log"
biotools_logo_path = '/n/core/Bioinformatics/analysis/CompBio/boweny/nf-Pipeline/robopubdata/Scundo_roboPub/assets/logo/BioTools_transparent_PData.png'
sender_email = "bioinfo@stowers.org"
search_txt_name = "*_*_*+*.csv"
data_folder = "/n/core/Bioinformatics/PDataDIY"

if __name__ == "__main__":
    new_pipeline_run(file_log, search_txt_name, data_folder, biotools_logo_path, sender_email) 
