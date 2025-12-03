#!/usr/bin/env python
import pandas as pd 
import argparse
import re

def replace_special_characters(input_string):
    # Define a regex pattern to match special characters
    pattern = r'[^a-zA-Z0-9\-\+]'  # Match any character that is not a letter, digit, "-", or "+"
    
    # Replace special characters with "_"
    result = re.sub(pattern, '_', input_string)
    
    # Replace "+" with "_pos_"
    result = result.replace('+', '_pos_')
    
    # Convert the result to lowercase
    result = "s_" + result.lower()
    
    return result

parser = argparse.ArgumentParser()
parser.add_argument('-o', '--output_dir', default="./", help="Output directory, default=cwd, default='./'")
parser.add_argument('-s','--samplesheet')
parser.add_argument("-m", '--metadata_samplesheet', help='provide ProjectID_samplesheet.tsv output processed from nf-core fetching pipeline')
args=parser.parse_args()

df_sample_info = pd.read_csv(args.samplesheet, sep="\t") 

order_list = df_sample_info["molngID"].to_list()
secundoName = df_sample_info["secundoname"].to_list()
sampleName = df_sample_info["samplename"].to_list()
libraryID = df_sample_info["libID"].to_list()

df_metadata = pd.read_csv(args.metadata_samplesheet, sep="\t")
df_metadata_cleaned = df_metadata[df_metadata["run_accession"].isin(libraryID)]
df_metadata_cleaned = df_metadata_cleaned.set_index("run_accession").loc[libraryID].reset_index()
print(df_metadata_cleaned)

df_target_tsv = pd.DataFrame()
df_target_tsv["Order"] = order_list
df_target_tsv["Study Alias"] = df_metadata_cleaned["study_alias"]
df_target_tsv["Secundo Name"] = secundoName
df_target_tsv["Sample Name"] = sampleName
df_target_tsv["Library"] = libraryID
df_target_tsv["Experiment Accession"] = df_metadata_cleaned["sample"]
df_target_tsv["Sample Alias"] = df_metadata_cleaned["sample_alias"]

df_target_tsv.to_csv("targets.tsv",sep="\t",index=False)