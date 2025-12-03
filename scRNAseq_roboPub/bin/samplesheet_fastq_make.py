#!/usr/bin/env python

import pandas as pd 
import argparse
import sys
import os
from pathlib import Path


parser = argparse.ArgumentParser()
parser.add_argument('--metadata_tsv', '-m',help="metadata_tsv nf-fetching")
parser.add_argument('--genome_version', '-g')
parser.add_argument('--species_name', '-s')
parser.add_argument('--annotation', '-a')
parser.add_argument('--requesting_department', '-d')
parser.add_argument('--requester', '-r')
args=parser.parse_args()


def fastq_rename_onSize(fastq_dir: Path) -> str:
    """ Rename fastq files in the directory based on size, largest is R2 """
    run_samples = list({ "_".join(f.name.split("_")[0:2]) 
                    for f in fastq_dir.iterdir() 
                    if f.is_file() and f.name.endswith(".fastq.gz") })
    
    for run_sample in run_samples:
        # One run at a time        
        samplename = run_sample.split("_")[0]
        same_run_fastqs = [f for f in fastq_dir.iterdir() if f.is_file() and f.name.startswith(run_sample) and f.name.endswith(".fastq.gz")]
        same_run_fastqs_sizeSorted = sorted(same_run_fastqs, key=lambda x: x.stat().st_size, reverse=True) # Sort by size, largest first
        print(run_sample, samplename, same_run_fastqs_sizeSorted) # for checking
        R2_fastq = same_run_fastqs_sizeSorted[0]
        R1_fastq = same_run_fastqs_sizeSorted[1]
        new_fastq_name_R2 = f"{samplename}_S1_L001_R2_001.fastq.gz"
        new_fastq_name_R1 = f"{samplename}_S1_L001_R1_001.fastq.gz"
        new_fastq_path_R2 = os.path.join(fastq_dir, new_fastq_name_R2)
        new_fastq_path_R1 = os.path.join(fastq_dir, new_fastq_name_R1)
        """ If the target name already exists, add a suffix number """
        i = 1
        while os.path.exists(new_fastq_path_R2) or os.path.exists(new_fastq_path_R1):
            new_fastq_path_R2 = new_fastq_path_R2.replace(f"_00{i}.fastq.gz", f"_00{i+1}.fastq.gz")
            new_fastq_path_R1 = new_fastq_path_R1.replace(f"_00{i}.fastq.gz", f"_00{i+1}.fastq.gz")
            i= i + 1
        print(f"Renaming {R2_fastq} to {new_fastq_path_R2}")
        print(f"Renaming {R1_fastq} to {new_fastq_path_R1}")
        R2_fastq.rename(new_fastq_path_R2)
        R1_fastq.rename(new_fastq_path_R1)
    

""" Make samplesheet metadata tsv table from nf-fetching results """
df_meta_info = pd.read_csv(args.metadata_tsv, sep="\t", dtype=str)
df_samplesheet = pd.DataFrame()
df_samplesheet['libID'] = df_meta_info['sample'].unique()
df_samplesheet['genomeVersion'] = [args.genome_version] * len(df_samplesheet)
df_samplesheet['speciesName'] = [args.species_name] * len(df_samplesheet)
df_samplesheet['requestingDepartment'] = [args.requesting_department] * len(df_samplesheet)
df_samplesheet['requester'] = [args.requester] * len(df_samplesheet)
df_samplesheet['molngID'] = df_meta_info['study_accession'].to_list()[0:len(df_samplesheet)]

fastq_dir = Path(os.path.dirname(df_meta_info['fastq_1'][0])) # This is the PDIY path to the fastq files
fastq_rename_onSize(fastq_dir)

df_samplesheet['fastq_dir'] = [fastq_dir] * len(df_samplesheet)
df_samplesheet.to_csv("samplesheet.csv", index=False)