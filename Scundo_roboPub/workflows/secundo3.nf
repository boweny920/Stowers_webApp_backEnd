include {STAR_n_mkdirs; RSEM_calculate; ERCC_control; picard_run} from "../modules/core.nf"
include {STAR_Bacteria; ERCC_Bacteria; FeatureCount; picard_Bacteria} from "../modules/bacterial.nf"

workflow SECUNDO3 {
    take:
    meta

    main:
    STAR_n_mkdirs(meta)
    RSEM_calculate(STAR_n_mkdirs.out)
    ERCC_control(STAR_n_mkdirs.out)
    picard_run(STAR_n_mkdirs.out)

    emit:
    rsem = RSEM_calculate.out.collect()
    ercc = ERCC_control.out.collect()
    picard = picard_run.out.collect()
    
}

workflow SECUNDO_BACTERIA {
    take:
    meta

    main:
    STAR_Bacteria(meta)
    ERCC_Bacteria(STAR_Bacteria.out)
    FeatureCount(STAR_Bacteria.out)
    picard_Bacteria(STAR_Bacteria.out)

    emit:
    feature_count = FeatureCount.out.collect()
    ercc = ERCC_Bacteria.out.collect()
    picard = picard_Bacteria.out.collect()
}