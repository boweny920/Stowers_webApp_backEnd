process samplesheet_process_publicSRAGEO { // Need to test!

    label 'lil_mem'

    input:
    val fetching_sample_sheet

    output:
    path "Secundo3_SampleSheet_PublicData.tsv"

    // publishDir "${launchDir}" , mode: 'copy'

    script:

    """
    
    fetching_SampleSheet_connect.py \
        -s ${fetching_sample_sheet} \
        -i ${params.roboSamplesheet} \
        -l ${params.lab} \
        -r ${params.requester} \
        -g ${params.genomeVer} \
    """
}
