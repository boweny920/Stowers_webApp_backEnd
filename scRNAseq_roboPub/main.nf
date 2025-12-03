include {NX2K_10X} from "./workflows/PrimeNX2K.nf"

def report 

workflow {
    NX2K_10X(params.metadata)
    report = NX2K_10X.out
}

workflow.onComplete {

    def msg = """\
        SingleCell_RoboPUB Pipeline execution summary
        ---------------------------
        Completed at: ${workflow.complete}
        Duration    : ${workflow.duration}
        workDir     : ${workflow.workDir}
        Order type : Public Data ScRNAseq 
        Job status : ${ workflow.success ? "Success! Run Report link : ${report.value}" : "failed, error message: ${workflow.errorMessage}" }
        """
        .stripIndent()
    
    println msg 
    sendMail(to: "${params.admin_email}", subject: "SingleCell Public Data pipeline execution finished", body: msg)
}