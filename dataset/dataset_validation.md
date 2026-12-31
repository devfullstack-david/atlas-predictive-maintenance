# Atlas Steelworks — Dataset Validation

The 12 approved dataset validation groups below were completed in the [Google Colab validation notebook](https://colab.research.google.com/drive/1BZKVrGYz0xhtkMa_vsYXmzFR0dxgHAc2?usp=sharing). Reference outcomes apply to the seed-42 simulation. The notebook is the primary validation record; standalone validation scripts are no longer retained in the repository. ML-specific labeling, splitting and model/alert evaluation are outside this scope.

| ID | Validation | Importance | Status | Expected result / review criterion |
|---|---|---|---|---|
| 01 | CSV schema, structure and data types | Critical | Completed in Google Colab | 8 telemetry fields, 7 event fields, valid types and timestamps; reference counts 1,003,364 and 628. |
| 02 | Missing values and duplicate records | Critical | Completed in Google Colab | Zero missing-value rule violations or duplicate keys. |
| 03 | Allowed values and sensor ranges | Critical | Completed in Google Colab | Zero invalid categories or out-of-range measurements. |
| 04 | Temporal integrity | Critical | Completed in Google Colab | Valid dates, shifts, five-minute alignment and operating-hours progression. |
| 05 | Telemetry, event and maintenance consistency | Critical | Completed in Google Colab | Matching machine references and corrective events; no telemetry during downtime. |
| 06 | Descriptive statistics and sensor distributions | Critical | Completed in Google Colab | Review summary statistics, percentiles, model/machine distributions, IQR tails, operating bands and histograms. |
| 07 | Sensor correlations | Critical | Completed in Google Colab | Review overall and model-level Pearson and Spearman relationships. |
| 08 | Temporal sensor dependencies | High | Completed in Google Colab | Review 5–60 minute autocorrelation and cross-sensor lagged associations within continuous sessions. |
| 09 | Failure frequency, distribution and recurrence | Critical | Completed in Google Colab | Reference: 233 failures, 233 corrective and 162 preventive events; review category mix and annual machine/model rates. |
| 10 | Failure and maintenance duration | High | Completed in Google Colab | Review failure and maintenance durations against simulation assumptions. |
| 11 | Preventive maintenance intervals | Critical | Completed in Google Colab | Reference: mean 501.66 operating hours; range 450.08–549.58. |
| 12 | Pre-failure degradation and precursor coverage | Critical | Completed in Google Colab | Review pre-failure sensor shifts, coverage by type/model and contextual zero-pressure readings. |

## Dataset purpose

The synthetic Atlas Steelworks dataset represents CNC machine telemetry, failures and preventive/corrective maintenance. It supports **classification** (failure occurrence and failure type), **regression** (time remaining until failure), **time-series forecasting** (sensor trends and degradation), and **recurrence or survival analysis** (time between failures). These are potential machine-learning problems, not claims of proven predictive performance.
