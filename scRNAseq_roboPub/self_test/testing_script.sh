#!/bin/bash

ml nextflow

nextflow run ../main.nf \
    --metadata /n/ngs/tools/robopubdata/scRNAseq_roboPub/test/test_samplesheet.tsv \
    --genome GRCm39 --species_name Mus_musculus --annotation Ens_110 \
    --requesting_department CompBio --requester by2747 \
    -resume