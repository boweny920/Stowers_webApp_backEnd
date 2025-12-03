#!/usr/bin/env python
import subprocess
import os
from config.general import NF_FETCHING, SCUNDO_PUB, FASTA_DIR, LOGO_PATH, SENDER_EMAIL, SCRNA_PUB, ROBOINDEX_CSV
from Download_Fastqs.email_fastq_links import EMAIL_LINKS
import pandas as pd
import shutil
from config.additional_email_notifications import AdditionalEmailNotifications
import time


class RoboPubData:
    def __init__(self, sra_list, download_dir, lab, requester, genomeVer, genomeAnnotation, analysisType):
        self.sraList = sra_list  # instance variable
        self.download_dir = os.path.abspath(download_dir)
        self.lab = lab
        self.requester = requester
        self.genomeVer = genomeVer
        self.genomeAnnotation = genomeAnnotation  # Added genome annotation
        self.analysisType = analysisType  # Added analysis type
        
    def command_with_retry(self, command, retries=5, wait=120):
        attempt = 0
        while attempt < retries:
            try:
                with subprocess.Popen(command, shell=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
                    for line in proc.stdout:
                        print(line, end='')  # print output line as it arrives
                    proc.wait()  # wait for the process to finish
                    if proc.returncode != 0:
                        raise subprocess.CalledProcessError(proc.returncode, command)
                    return True  # Success, end the function

            except subprocess.CalledProcessError as e:
                attempt += 1
                print(f"Attempt {attempt} failed: {e.stderr}")
                if attempt == retries:
                    print("All retry attempts failed.")
                    return False
                print(f"Retrying in {wait} seconds...")
                time.sleep(wait)
                
    def run_nf_fetching(self, SC_RUN=False):
        # if SC_RUN:
        #     command = [
        #         "/usr/local/bin/srun", "--mem", "100G", "--cpus-per-task", "30", "--time", "4-00:00:00",  # This process will run on a compute node
        #         "/opt/apps/dev/local/nextflow/25.04.2/nextflow", "run", f"{NF_FETCHING}/main.nf",
        #         "-profile", "mamba",
        #         "--input", self.sraList,
        #         "--outdir", self.download_dir,
        #         "--download_method", "sratools",
        #         "-resume",
        #     ]
        # else:
        #     command = [
        #         "/usr/local/bin/srun", "--mem", "100G", "--cpus-per-task", "30", "--time", "2-00:00:00",   # This process will run on a compute node
        #         "/opt/apps/dev/local/nextflow/25.04.2/nextflow", "run", f"{NF_FETCHING}/main.nf",
        #         "-profile", "mamba",
        #         "--input", self.sraList,
        #         "--outdir", self.download_dir,
        #         "-resume",
        #     ]
        
        """Making all downloads the same, using sratools, this is after ftp experiencing too many connection issues"""
        
        command = (
                f"source /home/compbio_svc/.bash_profile; source /home/compbio_svc/.bashrc; source /etc/profile; "
                f"/usr/local/bin/srun --mem 100G --cpus-per-task 30 --time 4-00:00:00 "
                f"/opt/apps/dev/local/nextflow/25.04.2/nextflow run {NF_FETCHING}/main.nf "
                f"-profile conda --input {self.sraList} --outdir {self.download_dir} "
                f"--download_method sratools "
        )
        
        print(f"Running nf-core fetching with command: {command}")

        run_status = self.command_with_retry(command)

        if run_status:    
            return f"{self.download_dir}/samplesheet/samplesheet.csv"
        else:
            print("Error running nf-core fetching.")
            return False
    
    def run_scundo_pub(self, nf_fetch_samplesheet):
        
        command = f"""source /home/compbio_svc/.bash_profile; \
            source /home/compbio_svc/.bashrc; \
            source /etc/profile; \
            PATH="/usr/local/bin:$PATH"; \
            /opt/apps/dev/local/nextflow/25.04.2/nextflow run {SCUNDO_PUB}/main.nf \
            --SampleSheet {nf_fetch_samplesheet} \
            --lab {self.lab} \
            --requester {self.requester} \
            --genomeVer {self.genomeVer} \
            --annotation {self.genomeAnnotation} \
            --jobID {os.path.basename(self.download_dir)}
            """
        
        print(f"Running Scundo Pub with command: {command}")
        
        try:
            with subprocess.Popen(command, shell=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True, executable="/bin/bash") as proc:
                for line in proc.stdout:
                    print(line, end='')
                proc.wait()
                if proc.returncode != 0:
                    raise subprocess.CalledProcessError(proc.returncode, command)
                
                return True
        
        except subprocess.CalledProcessError as e:
            print(f"Error running Scundo Pub: {e.stderr}")
            return False

    def metadata_fastq_copy(self, project_ID, SampleSheet_csv):
        """
        Copy metadata and FASTQ files to the FASTA directory.
        project_ID: e.g. by2747_PRJNA929041 
        """
        pub_project_dir = f"{FASTA_DIR}/{self.requester}_{project_ID}/"
        if not os.path.exists(pub_project_dir):
            os.makedirs(pub_project_dir)
        
        # Copy metadata CSV
        parent_dir = os.path.dirname(SampleSheet_csv)  # .../by2747_CompBio_2025-08-05_10-17-10/samplesheet
        target_dir = os.path.basename(os.path.dirname(parent_dir))  # by2747_CompBio_2025-08-05_10-17-10

        shutil.copy(SampleSheet_csv, f"{pub_project_dir}/metadata.{target_dir}.tsv")

        # Copy FASTQ files
        fastq_dir = f"{self.download_dir}/fastq/"
        df_samplesheet = pd.read_csv(SampleSheet_csv, dtype=str, sep="\t")
        for index, row in df_samplesheet.iterrows():
            sampleID = row['sample']
            for file in os.listdir(fastq_dir):
                if file.endswith(".fastq.gz") and file.startswith(sampleID):
                    src_file = os.path.join(fastq_dir, file)
                    dest_file = os.path.join(pub_project_dir, file)
                    shutil.copy(src_file, dest_file)
        
        print(f"Metadata and FASTQ files copied to {pub_project_dir}")
        
        return pub_project_dir

    def run_scRNA_pub(self, nf_fetch_samplesheet):
        
        df_robo = pd.read_csv(ROBOINDEX_CSV, dtype=str)
        species_name = df_robo[df_robo['id'] == self.genomeVer]['name'].values[0]
        
        command = f"""source /home/compbio_svc/.bash_profile; \
        source /home/compbio_svc/.bashrc; \
        source /etc/profile; \
        PATH="/usr/local/bin:$PATH"; \
        /opt/apps/dev/local/nextflow/25.04.2/nextflow run {SCRNA_PUB}/main.nf \
            --metadata {nf_fetch_samplesheet} \
            --genome {self.genomeVer} \
            --species_name {species_name} \
            --annotation {self.genomeAnnotation} \
            --requesting_department {self.lab} \
            --requester {self.requester} \
            --jobID {os.path.basename(self.download_dir)}
        """

        print(f"Running scRNA Pub with command: {command}")
        
        try:
            with subprocess.Popen(command, shell=True, stderr=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
                for line in proc.stdout:
                    print(line, end='')
                proc.wait()
                if proc.returncode != 0:
                    raise subprocess.CalledProcessError(proc.returncode, command)
                
                return True
        
        except subprocess.CalledProcessError as e:
            print(f"Error running scRNA Pub: {e.stderr}")
            return False
    
    def run(self):
        
        """Download Fastqs for SC RNA seq and bulk are different"""
        if "scRNA-Seq-GEX" in self.analysisType:
            nf_fetch_samplesheet = self.run_nf_fetching(SC_RUN=True)
        else:
            nf_fetch_samplesheet = self.run_nf_fetching()
        """"""
        
        if not nf_fetch_samplesheet:
            print("NF-Core fetching failed.")
            return nf_fetch_samplesheet # This will be False if the fetching failed
        else:
            ## bulk RNA Seq analysis
            if "bulk-RNA-Seq" in self.analysisType:
                print("Bulk RNA-Seq analysis type detected.")
            
                # Check how many projects the samples belong to
                samplesheet_df = pd.read_csv(nf_fetch_samplesheet)
                molng_IDlist = samplesheet_df['study_accession'].unique().tolist()

                if len(molng_IDlist) > 1:
                    print(f"Warning: The samples belong to multiple projects: {molng_IDlist}")
                    run_results = []
                    fastq_paths = []
                    # Going through each project and running Scundo Pub
                    for molng_ID in molng_IDlist: # MOLNG_ID here refers to the project ID, e.g. PRJNA929041
                        df_oneProject = samplesheet_df[samplesheet_df['study_accession'] == molng_ID]
                        samplesheet_tsv = f"{self.download_dir}/samplesheet/{molng_ID}_samplesheet.tsv"
                        df_oneProject.to_csv(samplesheet_tsv, sep="\t", index=False)
                        fastq_path = self.metadata_fastq_copy(molng_ID, samplesheet_tsv)  # Copy the data over to the public data dir
                        fastq_paths.append(fastq_path)
                        success = self.run_scundo_pub(samplesheet_tsv)
                        if success:
                            print(f"Scundo Pub run {samplesheet_tsv} completed successfully.")
                        else:
                            print(f"Scundo Pub run {samplesheet_tsv} failed.")
                            exit(1)
                            
                        run_results.append(success)
                    # Return True if all runs were successful
                    if all(run_results):
                        return True
                    else:
                        fastq_path_string = ",".join(fastq_paths)
                        AdditionalEmailNotifications.DownloadPass_JobFailed(fastq_path_string, self.requester, os.path.basename(self.download_dir))
                        return False
                    
                else:
                    print(f"All samples belong to the same project: {molng_IDlist[0]}")
                    molng_ID = molng_IDlist[0]
                    df_oneProject = samplesheet_df
                    samplesheet_tsv = f"{self.download_dir}/samplesheet/{molng_ID}_samplesheet.tsv"
                    df_oneProject.to_csv(samplesheet_tsv, sep="\t", index=False)
                    fastq_path_string = self.metadata_fastq_copy(molng_ID, samplesheet_tsv)  # Copy the data over to the public data dir
                    success = self.run_scundo_pub(samplesheet_tsv)
                    if success:
                        print(f"Scundo Pub run {samplesheet_tsv} completed successfully.")
                        return success
                    else:
                        print(f"Scundo Pub run {samplesheet_tsv} failed.")
                        AdditionalEmailNotifications.DownloadPass_JobFailed(fastq_path_string, self.requester, os.path.basename(self.download_dir))
                        return False

            ## Download Fastqs analysis type
            elif "Download-Fastqs" in self.analysisType:
                print("Download Fastqs analysis type detected.")
                # For Download Fastqs, we just copy the metadata and fastq files
                # Check how many projects the samples belong to
                samplesheet_df = pd.read_csv(nf_fetch_samplesheet)
                molng_IDlist = samplesheet_df['study_accession'].unique().tolist()

                if len(molng_IDlist) > 1:
                    print(f"Warning: The samples belong to multiple projects: {molng_IDlist}")
                    fastq_paths = []
                    # Going through each project and running Scundo Pub
                    for molng_ID in molng_IDlist: # MOLNG_ID here refers to the project ID, e.g. PRJNA929041
                        df_oneProject = samplesheet_df[samplesheet_df['study_accession'] == molng_ID]
                        samplesheet_tsv = f"{self.download_dir}/samplesheet/{molng_ID}_samplesheet.tsv"
                        df_oneProject.to_csv(samplesheet_tsv, sep="\t", index=False)
                        fastq_path = self.metadata_fastq_copy(molng_ID, samplesheet_tsv)  # Copy the data over to the public data dir
                        fastq_paths.append(fastq_path)
                    fastq_path_string = ",".join(fastq_paths)
                    EMAIL_LINKS(fastq_path_string, self.requester, os.path.basename(self.download_dir)).generate_email_body(LOGO_PATH, SENDER_EMAIL)
                    print("Data download option completed and email sent with links.")
                    return True
                
                else:
                    print(f"All samples belong to the same project: {molng_IDlist[0]}")
                    molng_ID = molng_IDlist[0]
                    df_oneProject = samplesheet_df
                    samplesheet_tsv = f"{self.download_dir}/samplesheet/{molng_ID}_samplesheet.tsv"
                    df_oneProject.to_csv(samplesheet_tsv, sep="\t", index=False)
                    fastq_path = self.metadata_fastq_copy(molng_ID, samplesheet_tsv)  # Copy the data over to the public data dir
                    EMAIL_LINKS(fastq_path, self.requester, os.path.basename(self.download_dir)).generate_email_body(LOGO_PATH, SENDER_EMAIL)
                    print("Data download option completed and email sent with links.")
                    return True
                
            elif "scRNA-Seq-GEX" in self.analysisType:
                print("scRNA-Seq GEX analysis type detected.")
                
                samplesheet_df = pd.read_csv(nf_fetch_samplesheet)
                molng_IDlist = samplesheet_df['study_accession'].unique().tolist()
                
                if len(molng_IDlist) > 1:
                    print(f"Warning: The samples belong to multiple projects: {molng_IDlist}")
                    run_results = []
                    fastq_paths = []
                    # Going through each project and running Scundo Pub
                    for molng_ID in molng_IDlist: # MOLNG_ID here refers to the project ID, e.g. PRJNA929041
                        df_oneProject = samplesheet_df[samplesheet_df['study_accession'] == molng_ID]
                        samplesheet_tsv = f"{self.download_dir}/samplesheet/{molng_ID}_samplesheet.tsv"
                        df_oneProject.to_csv(samplesheet_tsv, sep="\t", index=False)
                        fastq_path = self.metadata_fastq_copy(molng_ID, samplesheet_tsv)  # Copy the data over to the public data dir
                        fastq_paths.append(fastq_path)
                        success = self.run_scRNA_pub(samplesheet_tsv)
                        if success:
                            print(f"scRNA Pub run {samplesheet_tsv} completed successfully.")
                        else:
                            print(f"scRNA Pub run {samplesheet_tsv} failed.")
                            exit(1)
                            
                        run_results.append(success)
                    # Return True if all runs were successful
                    if all(run_results):
                        return True
                    else:
                        fastq_path_string = ",".join(fastq_paths)
                        AdditionalEmailNotifications.DownloadPass_JobFailed(fastq_path_string, self.requester, os.path.basename(self.download_dir))
                        return False
                    
                    
                else:
                    print(f"All samples belong to the same project: {molng_IDlist[0]}")
                    molng_ID = molng_IDlist[0]
                    df_oneProject = samplesheet_df
                    samplesheet_tsv = f"{self.download_dir}/samplesheet/{molng_ID}_samplesheet.tsv"
                    df_oneProject.to_csv(samplesheet_tsv, sep="\t", index=False)
                    fastq_path_string = self.metadata_fastq_copy(molng_ID, samplesheet_tsv)  # Copy the data over to the public data dir
                    success = self.run_scRNA_pub(samplesheet_tsv)
                    if success:
                        print(f"scRNA Pub run {samplesheet_tsv} completed successfully.")
                        return success
                    else:
                        print(f"scRNA Pub run {samplesheet_tsv} failed.")
                        AdditionalEmailNotifications.DownloadPass_JobFailed(fastq_path_string, self.requester, os.path.basename(self.download_dir))
                        return False
                
                
if __name__ == "__main__":
    
    import argparse
    argparser = argparse.ArgumentParser(description="Run RoboPubData with parameters.")
    argparser.add_argument("-d", "--download_dir", default="./", help="Output directory, default='./', need full path")
    argparser.add_argument("-s", "--sra_list", required=True, help="csv file of SRA IDs")
    argparser.add_argument("-l", "--lab", required=True, help="Lab name, e.g., 'Li_L'")
    argparser.add_argument("-r", "--requester", required=True, help="Requester name, e.g., 'by2747'")
    argparser.add_argument("-g", "--genomeVer", required=True, help="Genome version, e.g., 'GRCh38'")
    argparser.add_argument("-a", "--genomeAnnotation", required=True, help="Genome annotation, e.g., 'GRCh38.p13'")
    argparser.add_argument("-t", "--analysisType", required=True, help="Analysis type")
    args = argparser.parse_args()

    result = RoboPubData(
        sra_list=args.sra_list,
        download_dir=args.download_dir,
        lab=args.lab,
        requester=args.requester,
        genomeVer=args.genomeVer,
        genomeAnnotation=args.genomeAnnotation,
        analysisType=args.analysisType
    ).run()
    
    if result:
        print("RoboPubData run completed successfully.")
    else:
        print("RoboPubData run failed. Check the errors for details.")
        exit(1)
