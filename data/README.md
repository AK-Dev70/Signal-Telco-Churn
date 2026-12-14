# Source file

The upstream CSV is [Telco-Customer-Churn.csv](https://github.com/IBM/telco-customer-churn-on-icp4d/blob/master/data/Telco-Customer-Churn.csv) from IBM’s telco churn code pattern. The original repository license is included as [IBM-LICENSE.txt](IBM-LICENSE.txt). IBM is the source of the sample data and does not endorse this analysis.

- Original size of 970,457 bytes, 7,043 rows and 21 fields
- SHA-256 of the unmodified file `16320c9c1ec72448db59aa0a26a0b95401046bef5d02fd3aeb906448e3055e91`
- Original Git blob `3de7a612d1609f25f21a455bda77948729369002`

The Windows archive includes the original file. The repository archive includes the download logic. Running the pipeline retrieves the file when absent and verifies it before processing. If IBM changes the file, the pipeline stops. Restore the matching CSV from the Windows archive. Do not resave the source through Excel because this changes the file bytes.

The source does not identify a currency in its monetary columns. USD is a presentation convention. The workflow preserves the supplied numeric values.
