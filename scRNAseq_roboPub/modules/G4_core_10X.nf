
process run_cellranger_G4{

    label 'big_mem'

    input:
    val meta

    output:
    tuple val(secondary_path), path("outs"), val(output_lib_folder), val(meta)

    publishDir "${output_lib_folder}", mode: 'copy'

    script:

    annotation = params.annotation 
    fastq_dir = meta.fastq_dir
    
    output_lib_folder = file("${params.outdir}/${meta.pi_name}/${meta.requester_name}/${meta.molngID}.${meta.refGenome}.${annotation}/${meta.libID}/")
    index_genome = "${meta.species}/${meta.refGenome}"
    secondary_path = "${params.outdir}/${meta.pi_name}/${meta.requester_name}/${meta.molngID}.${meta.refGenome}.${annotation}"
    
    output_lib_folder.mkdirs()
    
    """
    ml ${params.cellranger_ver}

    cellranger count --id ${meta.libID}-CellrangerOut --nopreflight --fastqs=${fastq_dir} --sample=${meta.libID} --transcriptome=${params.indexDir}/${index_genome}/annotation/${annotation}/10x/cellranger --chemistry=auto --disable-ui --create-bam true 

    cp -r ${meta.libID}-CellrangerOut/outs ./

    """
}

process combined_report_generate {

    label 'small_mem'
    // conda "${projectDir}/env/SC_PRIME.yml"
    conda "/home/compbio_svc/miniconda3/envs/SC_PRIME"

    input:
    tuple val(secondary_path), path(cellranger_outs)
    path samplesheet_csv

    output:
    val "https://webfs${secondary_path}/analysis_10xscRNASeq.html"

    script:
    
    """
    10xscRNAseqReport.py --secondary_path ${secondary_path} --samplesheet ${samplesheet_csv}
    """
}