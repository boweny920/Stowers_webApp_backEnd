def create_metadata_channel(LinkedHashMap row) {
    // create meta map
    def meta = [:]
    meta.libID = row.libID
    meta.refGenome = row.genomeVersion
    meta.species = row.speciesName
    meta.fastq_dir = row.fastq_dir
    meta.pi_name = row.requestingDepartment
    meta.molngID = row.molngID
    meta.requester_name = row.requester
    meta.annotation = row.annotation

    return meta
    }

process samplesheet_make {

    label 'small_mem'

    input:
    path meta_table_tsv

    output:
    path "samplesheet.csv"

    script:
    """
    samplesheet_fastq_make.py --metadata_tsv ${meta_table_tsv} \
        -g ${params.genome} \
        -s ${params.species_name} \
        -a ${params.annotation} \
        -d ${params.requesting_department} \
        -r ${params.requester}
    """
}

workflow SAMPLESHEET {
    take:
    lims_info_csv

    main:
    samplesheet_make(lims_info_csv)
    samplesheet_make.out.splitCsv ( header:true, sep:',' )
        .map { create_metadata_channel(it) }
        .set { data_meta }
    
    emit:
    samplesheet_csv = samplesheet_make.out
    meta = data_meta
}
