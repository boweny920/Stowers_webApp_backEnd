#!/bin/bash

while true; do
  /home/compbio_svc/miniconda3/envs/R-SECUNDO3/bin/python /n/ngs/tools/robopubdata/CronJob_PDataDIY.py &
  sleep 1
done



# FOLDER_TO_WATCH="test"
# inotifywait -m -r -e create --format '%w%f' $FOLDER_TO_WATCH | while read file; do
# if [[ "$file" == *"Download-Fastqs"*.csv ]] || [[ "$file" == *"bulk-RNA-Seq"*.csv ]]; then
#     full_path_file = $(readlink -f $file);
#     echo "File $full_path_file has been created."
# fi
# done
