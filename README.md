# openFDA Adverse Events Pipeline

A small data pipeline built on real drug adverse event reports from [openFDA](https://open.fda.gov/apis/downloads).

## Question
Which drugs and reactions show up together most often in the reports?

## Steps
| Script | What it does |
|---|---|
| `1_carregar.py` | Downloads one openFDA file and loads it into SQLite (`relato`, `medicamento`, `reacao`) |
| `2_perguntar.py` | Top 15 drug and reaction pairs, using the product name as reported |
| `3_investigar.py` | Shows how the same drug is written in different ways |
| `4_limpar.py` | Builds `medicamento_limpo` using the active substance field |

Run them in order with Python 3. No external libraries are needed.

## First results
Data: file 1 of 36 from 2026 Q3.

- 12,000 reports, 83,281 drug rows and 46,957 reaction rows
- 5,956 distinct drug names as reported
- 97.6% of drug rows (81,251) have an active substance
- Tirzepatide and nausea appear together in 141 reports. Under the name "Zepbound" alone, the count was 73.

## Limitations
- A report does not prove that the drug caused the reaction.
- This is one file only, so counts do not represent the whole quarter.
- Some reaction terms describe drug use or effectiveness (for example "off label use"), not a body reaction.
- Rows without an active substance are left out of the cleaned ranking.

## Next steps
Load more files, then add Spark, dbt and Airflow, one at a time.
