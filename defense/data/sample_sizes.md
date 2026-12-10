# Sample sizes of every sample and benchmark in Ch1 (for slides and the thesis)

| Source | Role | Items (variables) | Sample size | Status |
|---|---|---|---|---|
| Meta (this study) | sample | all 20 outcomes | 1,447 after cleaning (1,538 raw: 1,116 wave 1 + 422 wave 2); item n ranges 395–1,447 (e.g. `if20who` 395, `pres20` 988) | thesis + production DB |
| Prolific | comparison sample | all 20 | 1,197 (June–July 2025) | thesis body.tex:515 |
| LLM digital twins (Twin-2K-500) | comparison sample | all 20 | thesis says only "a similar number"; repo weights file has n = 1,198 | **state n in thesis** |
| GSS 2024 (NORC) | benchmark | 11: afirm1, conbus, conpress, health, if20who, immjobs, joblose, pres20, satfin, trust, vote20 | ~3,309 (per REMSD_NOTES); many items asked on a ballot subsample, item n ≈ 1,800 | **confirm in GSS 2024 codebook** |
| GSS 2022 (NORC) | benchmark | 4: famsuffr, hlthweb, poorserv, wwwhr | 4,149 (incl. 605 AmeriSpeak oversample); ballot items smaller | NORC release notes |
| CPS April 2024 basic monthly (Census/BLS) | benchmark | 3: bus, puwc, schenr | ~90k persons (repo estimate) | **confirm from the April 2024 file** |
| Pew, March 2023 (ATP) | benchmark | tiktok (50/28/22 matches the March 20–26 wave) | 3,576 | Pew; note the thesis wording ("…within the next year") is closer to the 2024 law than the 2023 question |
| Pew, May 2023 "How Americans View Data Privacy" (ATP) | benchmark | concernco (35/46/16/3) | 5,101 | Pew report |

Files used: `gssclean2024.dta`, `gssclean2022.dta`, `cpsclean202404.dta` (analysis-r/00_load_stata.R); variable→source mapping from `benchmark_means.csv`.
