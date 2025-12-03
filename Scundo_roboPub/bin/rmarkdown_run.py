#!/usr/bin/env python
import argparse
import subprocess
import os
import pandas as pd
import shutil

parser = argparse.ArgumentParser()
parser.add_argument('-d','--secundo_dir')
parser.add_argument('-g','--Reference_Genome')
parser.add_argument('-a','--Annotation_Version')
parser.add_argument('-r','--assest_dir')
parser.add_argument('-s','--scundo_samplesheet')
args = parser.parse_args()

df_scundo_samplesheet = pd.read_csv(args.scundo_samplesheet, dtype=str, sep="\t")

# Check how many samples are in the samplesheet
if len(df_scundo_samplesheet) == 1:
    print("Only one sample in the samplesheet, cross sample comparison is not needed.")
    rmarkdown_file = "analysis_rnaseq.singleSample.rmd"
else:
    rmarkdown_file = "analysis_rnaseq.rmd"

# Copy the Rmarkdown file to the secundo directory 
shutil.copy(os.path.join(args.assest_dir, rmarkdown_file), f"{args.secundo_dir}/analysis_rnaseq.rmd")

work_dir = str(args.secundo_dir).rstrip()

run_rmarkdown_file = os.path.join(work_dir, "analysis_rnaseq.rmd")

subprocess.run([f"R -e \"rmarkdown::render('{run_rmarkdown_file}', params = list(Reference_Genome = '{args.Reference_Genome}', Annotation_Version = '{args.Annotation_Version}'))\""],shell=True) # R -e "rmarkdown::render('sec_dir_path/analysis_rnaseq.rmd')"