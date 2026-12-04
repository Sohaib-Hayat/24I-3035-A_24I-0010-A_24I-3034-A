# LIFELINE generator

One command reproduces cases.xlsx from the group seed (the group number):

    python generator/generate.py --seed GROUP_NUMBER --out cases.xlsx

Needs Python 3.9+ and openpyxl. Runs in about 10 seconds. All randomness comes from the seed and the case number.
`sh run_all.sh GROUP_NUMBER` also runs the validator and rebuilds validator/tests and validation_report.txt.
