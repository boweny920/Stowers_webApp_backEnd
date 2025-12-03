params.SampleSheet = "" // full path required
params.lab = ""
params.requester = ""
params.roboSamplesheet = "/n/analysis/genomes/sampleSheet_ROBOINDEX_2023.csv"
params.user_email = "bioinfo@stowers.org"
params.bacteria = ""
params.genomeVer = ""
params.annotation = ""
params.species = ""
params.skip_biotools = ""
params.chip_cut_atac = ""
params.outdir = "/n/core/Bioinformatics/secondary"
params.indexDir = "/n/analysis/genomes"
params.jobID = ""

include {SAMPLESHEET_CHANNEL} from "./workflows/samplesheet_channel.nf"
include {SECUNDO3} from "./workflows/secundo3.nf"
include {SECUNDO_BACTERIA} from "./workflows/secundo3.nf"
include {FINAL_REPORT; Bacteria_REPORT} from "./workflows/final_report.nf"
include {run_RmarkDown_script} from "./modules/report_gen.nf"
include {samplesheet_process_publicSRAGEO} from "./modules/public_SRAGEO.nf"
include {result_email_send} from "./modules/report_gen.nf"


def report

workflow {
        if (!params.SampleSheet) { 
                exit 1, "ERROR: Provide input sample sheet for analysis."
        } else { // Pubulic SRA/GEO RNA-seq analysis block   
            if (!params.requester) {
                exit 1, "ERROR: Provide a requester ID for public data analysis."
            } else if (!params.lab) {
                exit 1, "ERROR: Provide a Lab ID for public data analysis."
            } else if (!params.genomeVer) {
                exit 1, "ERROR: Provide a genome version for public data analysis."
            } else {
                samplesheet_process_publicSRAGEO(params.SampleSheet)
                SAMPLESHEET_CHANNEL(samplesheet_process_publicSRAGEO.out) 
                if (params.bacteria) {
                    SECUNDO_BACTERIA(SAMPLESHEET_CHANNEL.out.data_meta)
                    Bacteria_REPORT(SECUNDO_BACTERIA.out.feature_count, SECUNDO_BACTERIA.out.ercc, SECUNDO_BACTERIA.out.picard, samplesheet_process_publicSRAGEO.out, SAMPLESHEET_CHANNEL.out.data_meta)
                    result_email_send(Bacteria_REPORT.out)
                    report = Bacteria_REPORT.out
                } else {
                    SECUNDO3(SAMPLESHEET_CHANNEL.out.data_meta)
                    FINAL_REPORT(SECUNDO3.out.rsem, SECUNDO3.out.ercc, SECUNDO3.out.picard, samplesheet_process_publicSRAGEO.out, SAMPLESHEET_CHANNEL.out.data_meta)
                    result_email_send(FINAL_REPORT.out)
                    report = FINAL_REPORT.out 
                    }
                }
        }
}


workflow.onComplete {

    def msg = """\
        Secundo3 Public Data Pipeline execution summary
        ---------------------------
        Completed at: ${workflow.complete}
        Duration    : ${workflow.duration}
        workDir     : ${workflow.workDir}
        Job status : ${ workflow.success ? "Success! SECUNDO run Report link : ${report.value}" : "failed, error message: ${workflow.errorMessage}" }
        """
        .stripIndent()
    
    println msg 
    sendMail(to: "${params.user_email}", subject: "Secundo3 Public Data pipeline execution finished", body: msg)
}
