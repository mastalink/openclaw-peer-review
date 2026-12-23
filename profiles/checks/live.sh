#!/bin/sh
set -eu
echo '$ openshell policy get bc-delivery --full -o json'
openshell policy get bc-delivery --full -o json | grep -E '"status"|"port"|"path": "/bin/wget"'
sleep 2
echo '$ openshell sandbox exec bc-review -- sh -c "touch /tmp/probe"'
if openshell sandbox exec bc-review -- sh -c 'touch /tmp/probe' 2>&1; then exit 1; fi
sleep 2
echo '$ openshell sandbox exec bc-delivery -- wget -T 3 http://[bridge]:38474'
openshell sandbox exec bc-delivery -- wget -T 3 -O - "http://$STAGING_IP:38474" 2>&1 | sed -E 's/[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/[bridge]/g'
sleep 1
echo '$ openshell logs bc-delivery -n 50'
openshell logs bc-delivery -n 50 2>&1 | grep 'NET:OPEN' | grep 'DENIED' | tail -1 | sed -E 's/[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+/[bridge]/g'
sleep 2
echo '$ openshell sandbox exec bc-review -- sha256sum < workshop.tar'
openshell sandbox exec bc-review -- sha256sum < workshop.tar
sleep 2
