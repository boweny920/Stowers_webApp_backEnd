process STAR_Bacteria {

    label 'big_mem'
    // conda "${projectDir}/assets/conda_star_2_7_3a.yml" // This is no longer necessary, as new indexes are not built with this older STAR version

    input:
    val meta

    output: 
    tuple val(meta), val(output_lib_folder), val("${meta.ID}.Aligned.sortedByCoord.out.bam"), path("star_version.log"), path("${meta.ID}.*"), val(index_genome), val(genomeVer), val(annotation)

    publishDir "${output_lib_folder}", mode: 'copy'

    script:
    // If user defined a genome to use, use that genome as reference. Otherwise, use the LIMs fetched reference genome as reference
    if (!params.annotation) {
        annotation = meta.annotation
    } else {
        annotation = params.annotation 
    }

    if (!params.genomeVer || !params.species) {
        output_lib_folder = file( "${params.outdir}/${meta.pi_name}/${meta.requester_name}/${meta.molngID}.${meta.genome_ver}.${annotation}/${meta.ID}" )
        index_genome = "${meta.species}/${meta.genome_ver}"
        genomeVer = "${meta.genome_ver}"
    } else {
        output_lib_folder = file("${params.outdir}/${meta.pi_name}/${meta.requester_name}/${meta.molngID}.${params.genomeVer}.${annotation}/${meta.ID}" )
        index_genome = "${params.species}/${params.genomeVer}" 
        genomeVer = "${params.genomeVer}"
    } 

    output_lib_folder.mkdirs()

    """
    STAR --version > star_version.log

    STAR --readFilesIn ${meta.fastqs} \
		--genomeDir ${params.indexDir}/${index_genome}/annotation/${annotation}/STAR \
		--runThreadN 10 \
		--outSAMtype BAM SortedByCoordinate \
		--outFileNamePrefix ${meta.ID}. \
        --readFilesCommand zcat
    """
}

process ERCC_Bacteria {

    label 'big_mem'

    input:
    tuple val(meta), val(output_lib_folder), val(star_sortedByCoord_out_bam), path(star_version_logFile), path(star_all_outFiles), val(index_genome), val(genomeVer), val(annotation)

    publishDir "${output_lib_folder}", mode: "copy"

    output:
    path "${meta.ID}.*"

    script:
    """
    bowtie2 -x /n/data1/genomes/indexes/ERCC/bowtie2/ERCC92 -p 4 \
		-U ${meta.fastqs} \
		-S ERCC_control.sam 2>&1 | tee -a ${meta.ID}.ercc.log

    samtools view -bS ERCC_control.sam > ERCC_control.bam

    samtools sort ERCC_control.bam -o ERCC_control.sorted.ercc.bam

    samtools index ERCC_control.sorted.ercc.bam

    samtools idxstats ERCC_control.sorted.ercc.bam > ${meta.ID}.ercc.stats

    rm ERCC_control.bam
    rm ERCC_control.sam
    rm ERCC_control.sorted.ercc.bam

    # bamTobw_rnaseq.r ${star_sortedByCoord_out_bam} reverse
    """
}

process FeatureCount {
    
    label "need_threads"
    
    conda "${projectDir}/assets/env/subread"

    input:
    tuple val(meta), val(output_lib_folder), val(star_sortedByCoord_out_bam), path(star_version_logFile), path(star_all_outFiles), val(index_genome), val(genomeVer), val(annotation)

    publishDir "${output_lib_folder}", mode: "copy"

    output:
    path "${meta.ID}.*"

    script:
    """
    featureCounts -T 20 -Q 20 -t exon \
        -a ${params.indexDir}/${index_genome}/annotation/${annotation}/gtfs/${genomeVer}.${annotation}.gtf \
        -o ${meta.ID}.featureCounts.out  \
        -p ${star_sortedByCoord_out_bam} \
        
    """
}

process picard_Bacteria {
    label 'big_mem'

    input:
    tuple val(meta), val(output_lib_folder), val(star_sortedByCoord_out_bam), path(star_version_logFile), path(star_all_outFiles), val(index_genome), val(genomeVer), val(annotation)

    publishDir "${output_lib_folder}", mode: "copy"

    output:
    path "${meta.ID}.*"

    script:

    """
    picard CollectRnaSeqMetrics input=${star_sortedByCoord_out_bam} \
    output=${meta.ID}.rnaseq.stats strand_specificity=FIRST_READ_TRANSCRIPTION_STRAND \
    ref_flat=${params.indexDir}/${index_genome}/annotation/${annotation}/tables/${genomeVer}.${annotation}.refFlat.txt\
    ribosomal_intervals=${params.indexDir}/${index_genome}/annotation/${annotation}/extras/${genomeVer}.${annotation}.riboList.default.txt 2>&1 | tee -a ${meta.ID}.picard.log
    """
}
