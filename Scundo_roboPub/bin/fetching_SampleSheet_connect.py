#!/usr/bin/env python

import sys
import pandas as pd 
import os 
import argparse
import re

def secundo_name_make(sampleName: str, lib_ID: str) -> str:
    # Define a regex pattern to match special characters
    pattern = r'[^a-zA-Z0-9\-\+]'  # Match any character that is not a letter, digit, "-", or "+"
    
    # Replace special characters with "_"
    result = re.sub(pattern, '_', sampleName)
    
    # Replace "+" with "_pos_"
    result = result.replace('+', '_pos_')
    
    # Convert the result to lowercase
    result = "s_" + result.lower() + "_" + lib_ID
    
    return result

parser = argparse.ArgumentParser()
parser.add_argument('-o', '--output_dir', default="./", help="Output directory, default=cwd, default='./'")
parser.add_argument('-s', '--samplesheet', help='provide id_mapping.csv output from nf-core fetching pipeline')
parser.add_argument("-i" , '--RoboIndex_samplesheet', default='/n/analysis/genomes/sampleSheet_ROBOINDEX_2023.csv')
parser.add_argument("-l" , '--lab')
parser.add_argument("-r" , '--requester')
parser.add_argument("-g", "--ref_genomeVer")
args=parser.parse_args()

df_sample_report = pd.read_csv(args.samplesheet, dtype=str, sep="\t")

available_genomesAnnotations = {}
available_genomeSpecies = {}
df_robosamplesheet = pd.read_csv(args.RoboIndex_samplesheet)
for index, row in df_robosamplesheet.iterrows():
    available_genomesAnnotations.setdefault( str(row["id"]), str(row["annotation_version"]) )
    available_genomeSpecies.setdefault( str(row["id"]), str(row["name"]) )

library_ids = [v for v in df_sample_report["run_accession"]] #LibraryID here is SRA ID

sample_report_dic = { "libID":[],"molngID":[],"secundoname":[], "samplename":[],
                     "genome_ver":[], "species":[], "annotation":[], 
                     "fastqs":[], "pi_name":[], 
                     "requester_name":[], "readType":[] }

for lib_ID in library_ids:
    sample_report_dic["libID"].append(lib_ID)
    
    if df_sample_report[df_sample_report["run_accession"]==lib_ID]["library_layout"].values[0] == "PAIRED":
        readType = "PairEnd"
        fastq_1 = df_sample_report[df_sample_report["run_accession"]==lib_ID]["fastq_1"].values[0]
        fastq_2 = df_sample_report[df_sample_report["run_accession"]==lib_ID]["fastq_2"].values[0]
        fastqs = " ".join([fastq_1, fastq_2]) # use space to join read 1 and read 2 fastqs
    else:
        readType = "SingleEnd"
        fastqs = df_sample_report[df_sample_report["run_accession"]==lib_ID]["fastq_1"].values[0]
        
    sample_report_dic["fastqs"].append(fastqs)
    sample_report_dic["readType"].append(readType)
    
    refernce = str(args.ref_genomeVer).strip()
    
    sample_report_dic["genome_ver"].append(refernce)
    
    if refernce in available_genomesAnnotations:
        sample_report_dic["annotation"].append(str(available_genomesAnnotations[refernce]).strip())
        sample_report_dic["species"].append(str(available_genomeSpecies[refernce]).strip())
    else:
        sys.exit(f"ref_genome {refernce} not in Reference index collection")

    sampleID = df_sample_report[df_sample_report["run_accession"]==lib_ID]["sample_title"].values[0]
    sample_report_dic["samplename"].append(sampleID)
    
    Secundo_ID = secundo_name_make(sampleID, lib_ID)
    sample_report_dic["secundoname"].append(Secundo_ID)
    
    PRJNA_ID = df_sample_report[df_sample_report["run_accession"]==lib_ID]["study_accession"].values[0]
    sample_report_dic["molngID"].append(PRJNA_ID)
    
    sample_report_dic["pi_name"].append(str(args.lab)) # As long as there is only one PI and requester for one MOLNG-ID, this will work file 
    sample_report_dic["requester_name"].append(str(args.requester)) 

df_info = pd.DataFrame(sample_report_dic)
outfile = os.path.join(args.output_dir, "Secundo3_SampleSheet_PublicData.tsv")
df_info.to_csv(outfile, index=False, sep="\t")