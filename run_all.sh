#!/bin/bash
set -e
pip install -q -r requirements.txt
python src/clean.py data/raw data/clean
python src/run_sql.py > report/12_answers_output.txt && echo "SQL answers saved to report/12_answers_output.txt"
python src/margin.py
python src/verify.py
