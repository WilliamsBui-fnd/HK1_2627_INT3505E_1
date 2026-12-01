#!/bin/sh
set -eu
cd "$(dirname "$0")"

printf '\n===== BAI 2: curl chung minh 4 lop bao ve =====\n'
printf '$ sh run_curl_proof.sh\n'
sh run_curl_proof.sh

printf '\n===== BAI 3: Prometheus va Grafana dang chay that =====\n'
printf '$ python3 verify_local_monitoring.py\n'
python3 verify_local_monitoring.py

printf '\nDa xong. Chup anh man hinh Terminal nay.\n'
