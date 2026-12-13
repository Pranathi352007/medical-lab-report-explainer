CBC reports from Bangladeshi diagnostic laboratories (1,185 records)

FILES
cbc_reports_bangladesh_deidentified.csv  One row per CBC report: lab, report month, age, sex, printed CBC values, recomputed checks (_Calc columns).
data_dictionary.csv                      Column name, meaning, type, count of non-missing values, min and max.
lab_printed_hb_reference_ranges.csv      Haemoglobin reference range printed by each of the 127 laboratories (read by eye; Confidence column).
benchmark_reference_set_A.csv            Benchmark ranges (Set A, shared laboratory template) used for the flag audit.
benchmark_reference_set_B_Haq2026.csv    Benchmark ranges (Set B) taken from Haq et al. 2026.

NOTES
- Blank cell = parameter not printed on that report.
- Age_Years: whole years from age 1; under 1 year kept to 2 decimals. Age_Group: Adult = 18+.
- Report_Month is YYYY-MM (day removed); 33 reports had no readable date.
- Units are in the column names: _g_dL, _10e6_uL, _pct, _fL, _pg, _per_cumm, _mm_hr.
- _Calc columns are recomputed from other printed values (e.g. HCT = RBC x MCV / 10) and are given for consistency checks, not as measured values.
- Record_ID is a sequential number. It does not link to any patient, image or laboratory ID.
- No diagnosis labels are included.
