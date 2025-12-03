include {SAMPLESHEET; samplesheet_make} from "../workflows/SampleSheet.nf"
include {run_cellranger_G4; combined_report_generate} from "../modules/G4_core_10X.nf"
include {cellbender; seurat_report; shiny_app_make; biotools_append; result_email_send} from "../modules/CellBender_SeuratInit.nf"

workflow NX2K_10X {
    take:
    lims_info_csv

    main:

    metadata = SAMPLESHEET(lims_info_csv)
    meta = metadata.meta
    samplesheet_csv = metadata.samplesheet_csv

    run_cellranger_G4(meta)
    cellbender(run_cellranger_G4.out)
    seurat_report(cellbender.out)

    def all_seurat_report_out = seurat_report.out
                                            .collect()
                                            .map{it[0,1]}

    combined_report_generate(all_seurat_report_out, samplesheet_csv)
    shiny_app_make(all_seurat_report_out, combined_report_generate.out)
    biotools_append(all_seurat_report_out, combined_report_generate.out)
    result_email_send(biotools_append.out, shiny_app_make.out)

    emit:
    result_email_send.out
}