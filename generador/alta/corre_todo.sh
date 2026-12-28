#!/bin/bash
# Prepara un embalse y clasifica sus imágenes de satélite. Uso: ./corre_todo.sh <id>
cd /home/user/alta
python3 prepara.py $1 >> dat/$1/prepara.out 2>&1 || exit 1
HILOS=3 python3 corre_sat.py $1 s2 > dat/$1/s2.out 2>&1
HILOS=3 python3 corre_sat.py $1 landsat > dat/$1/landsat.out 2>&1
echo fin > dat/$1/sat.fin
