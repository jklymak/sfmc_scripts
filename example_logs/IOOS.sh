#!/bin/bash
set -e
source ~cproof/.bash_profile

deployment=dfo-hal1002/dfo-hal1002-20240702/
IOOSdeployment=dfo-hal1002-20240702T1839

IOOSdir=~/processing/deployments/${deployment}/L0-profiles-IOOS/
profiledir=~/processing/deployments/${deployment}/L0-profiles/

cd ${profiledir}
# find files modified in the last two hours and copy them to IOOSdir
find . -maxdepth 1 -mmin -120 -type f -exec cp "{}" /${IOOSdir}/ \;

sleep 30

cd ${IOOSdir}

USER='C-PROOF'
HOST='gliders.ioos.us'
PASSWD='REDACTED'

/usr/local/bin/ftp -in $HOST <<END_SCRIPT
quote USER $USER
quote PASS $PASSWD
cd $IOOSdeployment
bin
mput *.nc
quit
END_SCRIPT

sleep 3

rm ${IOOSdir}/*.nc
