#!/bin/bash
# export A/B, organize with prefixes, zip
set -e
cd /tmp/cd
rm -rf outA outB outAC
MANTIS_VARIANT=A MANTIS_CNC=1 python3 a/mantis_case_v4.py /tmp/cd/outAC > logAC.txt 2>&1 &
MANTIS_VARIANT=A python3 a/mantis_case_v4.py /tmp/cd/outA > logA.txt 2>&1 &
MANTIS_VARIANT=B python3 a/mantis_case_v4.py /tmp/cd/outB > logB.txt 2>&1
wait
grep -h valid logA.txt logB.txt logAC.txt
E=/mnt/project-files/v1.8/enclosure_v1.8
for v in A B; do
  d=$E/$( [ $v = A ] && echo A_thin_bezel || echo B_thick_frame )
  for f in /tmp/cd/out$v/*.stl; do n=$(basename $f); case $n in *INSERT*) cp $f $d/stl/insert_option/${v}_$n;; *) cp $f $d/stl/${v}_$n;; esac; done
  for f in /tmp/cd/out$v/*.step; do cp $f $d/step/${v}_$(basename $f); done
done
mkdir -p $E/A_thin_bezel/cnc
for p in 1_front 2a_back_plate; do for x in stl step; do cp /tmp/cd/outAC/$p.$x $E/A_thin_bezel/cnc/A_${p}_CNC.$x; done; done
rm -f $E/A_thin_bezel/stl/insert_option/A_1_front_INSERT.stl $E/A_thin_bezel/step/A_1_front_INSERT.step
cp a/mantis_case_v4.py a/comps.py a/chk18.py $E/src/
cd $E && rm -f ../MANTIS_enclosure_v1.8m_A.zip ../MANTIS_enclosure_v1.8m_B.zip
zip -qr ../MANTIS_enclosure_v1.8m_A.zip A_thin_bezel src README.md images/button_nut_pocket_v17a_v18.png images/v18_* images/v18f_A_back_screws.png
zip -qr ../MANTIS_enclosure_v1.8m_B.zip B_thick_frame src README.md images/button_nut_pocket_v17a_v18.png images/v18_* images/v18f_B_back_screws.png
ls -la ../*.zip
