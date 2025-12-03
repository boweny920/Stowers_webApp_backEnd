process cellbender {
    label 'gpu'
    // conda "${projectDir}/env/cellbender.yml"
    conda "/home/compbio_svc/miniconda3/envs/cellbender"

    input:
    tuple val(secondary_path), path(cellranger_outs), val(output_lib_folder), val(meta)

    output:
    tuple val(secondary_path), val(output_lib_folder), val(meta), path("cellbender_output*")

    publishDir "${output_lib_folder}/cellbender_outs", mode: 'copy'

    script:
    """
    mkdir -p ${output_lib_folder}/cellbender_outs

    cellbender remove-background \
    --input  ${cellranger_outs}/raw_feature_bc_matrix.h5 \
    --output cellbender_output.h5 \
    --learning-rate 0.0001 \
    --cuda

    ptrepack --complevel 5 cellbender_output_filtered.h5:/matrix cellbender_output_filtered_seurat.h5:/matrix
    """
}

process seurat_report {
    label 'big_mem'
    // conda "${projectDir}/env/SC_PRIME.yml"
    conda "/home/compbio_svc/miniconda3/envs/SC_PRIME"

    input:
    tuple val(secondary_path), val(output_lib_folder), val(meta), val(cellbender_output_h5file)

    output:
    tuple val(secondary_path), val(output_lib_folder)

    script:

    annotation = params.annotation
    index_genome = "${meta.species}/${meta.refGenome}"
    genome_ver = meta.refGenome

    """
    Seurat_ReportGen.py --cellbender_folder ${output_lib_folder}/cellbender_outs --rmd ${projectDir}/assets/Seurat_Report_gen.rmd --mt_file ${params.indexDir}/${index_genome}/annotation/${annotation}/extras/${genome_ver}.${annotation}.mtGeneList.txt
    """
}

process shiny_app_make {
    label 'lil_mem'

    input:
    tuple val(secondary_path), val(output_lib_folder)
    val report_link
    
    output:
    tuple val(secondary_path), val(output_lib_folder)

    script:
    """
    Shiny_app_deploy.py --second_folder ${secondary_path} --wwwPath ${projectDir}/assets/SC_shiny/www
    """
}

process biotools_append {
    label 'small_mem'

    input:
    tuple val(secondary_path), path(cellranger_outs) 
    val report_link

    output:
    val report_link

    script:
    """
    mongodb_append.py -s ${secondary_path}
    """
}

process result_email_send {
    label 'local_job'

    input:
    val report_link
    tuple val(secondary_path), val(output_lib_folder)

    output:
    tuple val(secondary_path), val(output_lib_folder)

    script:
    """
    email_SC.py --receiver_email ${params.requester}@stowers.org \
        --result_link ${report_link} \
        --jobID ${params.jobID} \
        --sender_email binfo@stowers.org \
        --logo_image /n/core/Bioinformatics/analysis/CompBio/boweny/nf-Pipeline/robopubdata/Scundo_roboPub/assets/logo/BioTools_transparent_PData.png \
        --metadataSheet ${params.metadata}
    """
} 