# Codebook — Anonymized Dataset (`anonymized_dataset.csv`)

This codebook documents every variable in the supplementary anonymized dataset (`anonymized_dataset.csv`, N = 479 valid respondents). The survey (“Conflict Resolution Survey”) was administered in Ukrainian in 2025-02; responses were translated and encoded during ingestion. The Ukrainian originals and full response options are in `questionnaire_EN_UK.md`.

The `timestamp` column and the raw Ukrainian free-text columns for the four multiple-response items (which are fully represented by their binary indicator columns) were removed for anonymization and de-duplication; all derived indicator, `_code`, and `_english` columns are retained.

## 1. Survey-item variables

| # | Variable (English name) | Type | English question wording | Response coding |
|---|---|---|---|---|
| 1 | `discrimination_experienced` | Binary | Did you experience harassment/discrimination from any participant in the educational process during your studies at the University? | `1` = Так (Yes); `0` = Ні (No) |
| 2 | `discrimination_type` | Multiple response (select all that apply) | If you experienced harassment during your studies at the University, on what grounds? | One binary indicator per option (1 = selected, 0 = not): gender, age, beliefs, health, economic, residence, other |
| 3 | `discrimination_form` | Multiple response (select all that apply) | If harassment occurred, what forms did it take? | One binary indicator per option (1 = selected, 0 = not): verbal abuse, isolation, offensive jokes |
| 4 | `sexual_harassment` | Binary | Did you encounter sexual harassment from any participant in the educational process within the University? | `1` = Так (Yes); `0` = Ні (No) |
| 5 | `mediator_consulted` | Binary | If harassment (discrimination) or sexual harassment occurred, did you turn to mediators to build interaction and communication and to analyze and resolve the conflict situation? | `1` = Так (Yes); `0` = Ні (No) |
| 6 | `help_source` | Categorical (single response) | From whom would you expect help in resolving a conflict situation? | `1` = peers; `2` = curator; `3` = family; `4` = dean; `5` = vice rector; `6` = student government; `7` = trusted faculty; `8` = law enforcement; `9` = self resolution; `10` = department head; `11` = rector |
| 7 | `help_received` | Binary | If you filed complaints about violations of your rights, was help provided? | `1` = Так (Yes); `0` = Ні (No) |
| 8 | `support_type` | Categorical (single response) | In your opinion, what constitutes support when conflict situations involving sexual harassment, discrimination, or corruption arise? | `1` = legal awareness; `2` = student solidarity; `3` = parental support; `4` = faculty support; `5` = other support |
| 9 | `prevention_measures` | Categorical (single response) | Which measures, in your opinion, would help to prevent and resolve conflict situations? | `1` = group training; `2` = law enforcement; `3` = psychological help; `4` = third party |
| 10 | `corruption_definition` | Multiple response (select all that apply) | Which actions, in your opinion, are corrupt? (multiple answers allowed) | One binary indicator per option (1 = selected, 0 = not): bribery, abuse of power, extortion, nepotism, gift giving |
| 11 | `corruption_justified` | Binary | Do you believe that corruption is sometimes justified? | `0` = Корупція не виправдовує жодних обставин (Corruption is not justified under any circumstances); `1` = У певних випадках  корупція є засобом, що виправдовує мету (In certain cases corruption is a means that justifies the end) |
| 12 | `corruption_association` | Categorical (single response) | What do you associate the concept of corruption in higher education institutions with? | `1` = unqualified graduates; `2` = quick solution; `3` = faculty impudence; `4` = integral part; `5` = gratitude ritual; `6` = faculty welfare |
| 13 | `corruption_timing` | Ordinal | If you have had personal experience of, or are aware of, manifestations of corruption at the University, indicate the period during which this occurred. | `0` = almost impossible; `1` = once 3years; `2` = current year |
| 14 | `corruption_context` | Multiple response (select all that apply) | If you have had personal experience of, or are aware of, manifestations of corruption at the University, they are most widespread: (multiple answers allowed) | One binary indicator per option (1 = selected, 0 = not): exams, admission, expulsion risk, non academic, transfer |
| 15 | `corruption_initiator` | Categorical (single response) | If you have had personal experience of, or are aware of, manifestations of corruption at the University, from whom, in your opinion, did the initiative to participate in a corruption scheme more often come? | `1` = student family; `2` = faculty; `3` = other staff |
| 16 | `corruption_perpetrator` | Categorical (single response) | Who, in your opinion, is the offending party in a corruption scheme? | `1` = offerer; `2` = receiver; `3` = all parties; `4` = no one |
| 17 | `anticorruption_attitude` | Ordinal | Your attitude toward the Law of Ukraine “On the Prevention of Corruption”: | `1` = strongly against; `2` = situational violations; `3` = impossible comply |
| 18 | `grading_bias` | Ordinal | In your opinion, what is the probability of biased assessment by instructors of your personal knowledge during current and end-of-semester assessment? | `1` = low; `2` = medium; `3` = high |
| 19 | `gender` | Categorical (single response) | Your sex: | `0` = female; `1` = male |
| 20 | `age` | Continuous | Your age: | Integer years, range 17–55 |

## 2. Derived variable

| Variable | Type | Definition | Range |
|---|---|---|---|
| `corruption_definition_breadth` | Continuous (count) | Row sum of the five `corruption_definition_*` binary indicators (bribery, abuse_of_power, nepotism, extortion, gift_giving) — the number of behaviours a respondent classifies as corrupt | 0–5 |

> Additional analysis-time derived variables (e.g. `age_group`, `any_negative_experience`, `experience_typology`, `help_seeking_formality`, and the LCA `lca_class` assignment) are computed on the fly inside the analysis pipeline (`aisap/run_revision_analysis.py`) and are not stored in the CSV; their definitions are in `aisap/config/variable_codebook.yaml` (`derived_variables`).

## 3. CSV column dictionary

Companion columns generated during encoding for the analyzed variables. `_code` = numeric code, `_english` = English label, `{item}_{option}` = binary indicator (1/0) for a multiple-response option.

| Variable | Companion columns / encoding |
|---|---|
| `discrimination_experienced` | `discrimination_experienced` holds 1/0. |
| `discrimination_type` | Expanded into binary indicator columns: `discrimination_type_gender`, `discrimination_type_age`, `discrimination_type_beliefs`, `discrimination_type_health`, `discrimination_type_economic`, `discrimination_type_residence`, `discrimination_type_other`. Raw Ukrainian text column dropped from the CSV. |
| `discrimination_form` | Expanded into binary indicator columns: `discrimination_form_verbal_abuse`, `discrimination_form_isolation`, `discrimination_form_offensive_jokes`. Raw Ukrainian text column dropped from the CSV. |
| `sexual_harassment` | `sexual_harassment` holds 1/0. |
| `mediator_consulted` | `mediator_consulted` holds 1/0. |
| `help_source` | `help_source` (raw Ukrainian text), `help_source_code` (numeric), `help_source_english` (English label). |
| `help_received` | `help_received` holds 1/0. |
| `support_type` | `support_type` (raw Ukrainian text), `support_type_code` (numeric), `support_type_english` (English label). |
| `prevention_measures` | `prevention_measures` (raw Ukrainian text), `prevention_measures_code` (numeric), `prevention_measures_english` (English label). |
| `corruption_definition` | Expanded into binary indicator columns: `corruption_definition_bribery`, `corruption_definition_abuse_of_power`, `corruption_definition_extortion`, `corruption_definition_nepotism`, `corruption_definition_gift_giving`. Raw Ukrainian text column dropped from the CSV. |
| `corruption_justified` | `corruption_justified` holds 1/0. |
| `corruption_association` | `corruption_association` (raw Ukrainian text), `corruption_association_code` (numeric), `corruption_association_english` (English label). |
| `corruption_timing` | `corruption_timing` (raw Ukrainian text), `corruption_timing_code` (numeric), `corruption_timing_english` (English label). |
| `corruption_context` | Expanded into binary indicator columns: `corruption_context_exams`, `corruption_context_admission`, `corruption_context_expulsion_risk`, `corruption_context_non_academic`, `corruption_context_transfer`. Raw Ukrainian text column dropped from the CSV. |
| `corruption_initiator` | `corruption_initiator` (raw Ukrainian text), `corruption_initiator_code` (numeric), `corruption_initiator_english` (English label). |
| `corruption_perpetrator` | `corruption_perpetrator` (raw Ukrainian text), `corruption_perpetrator_code` (numeric), `corruption_perpetrator_english` (English label). |
| `anticorruption_attitude` | `anticorruption_attitude` (raw Ukrainian text), `anticorruption_attitude_code` (numeric), `anticorruption_attitude_english` (English label). |
| `grading_bias` | `grading_bias` (raw Ukrainian text), `grading_bias_code` (numeric), `grading_bias_english` (English label). |
| `gender` | `gender` holds the numeric code; `gender_english` holds the English label. |
| `age` | `age` holds the numeric value. |
| `corruption_definition_breadth` | Derived count (0–5), see Section 2. |

**Total columns in `anonymized_dataset.csv`: 56.**
