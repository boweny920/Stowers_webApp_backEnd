import pytest 
import sys
from config.additional_email_notifications import AdditionalEmailNotifications

def test_email_body_generation():
    fastq_paths = "/path/to/fastq1,/path/to/fastq2"
    requester = "by2747" # the test user
    jobid = "TEST12345"
    assert AdditionalEmailNotifications.DownloadPass_JobFailed(fastq_paths, requester, jobid) is True