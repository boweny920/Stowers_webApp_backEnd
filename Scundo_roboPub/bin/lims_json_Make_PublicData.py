#!/usr/bin/env python

import pandas as pd 
import argparse
import json

parser = argparse.ArgumentParser()
parser.add_argument('-o', '--output_dir', default="./", help="Output directory, default=cwd, default='./'")
parser.add_argument('-s', '--samplesheet')
args=parser.parse_args()

df_sample_info = pd.read_csv(args.samplesheet, sep="\t")

lims_info_dic = {"prnOrderNo":f"{df_sample_info['molngID'].tolist()[0]}",
                 "orderType":f"Public_RNAseq_data",
                 "genome":f"{df_sample_info['genome_ver'].tolist()[0]}",
                 "analysisGoals":f"Public_RNAseqData_analysis",
                 "readLength":f"CheckSRATable",
                 "readType":f"{df_sample_info['readType'].tolist()[0]}"}

with open("lims_order.json", "w") as newfile:
    json.dump(lims_info_dic, newfile)