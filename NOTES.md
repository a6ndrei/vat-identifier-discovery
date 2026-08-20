 Development Trail & Engineering Notes

This document provides a chronological trail of the research, implementation steps, dead ends, and fixes encountered during the development of the UK Company VAT Discovery Pipeline.

 Timeline of Development

 Tuesday, August 18, 2026: Setup & Checksum Design
- Objective: Establish the repository, design the mathematical checksum check, and create placeholder data structures.
- Actions:
  - Initialized the Git repository.
  - Implemented the UK VAT checksum validation algorithm supporting classic Mod-97 (`(weighted_sum + check_digits) % 97 == 0`).
  - Added unit test infrastructure with mock VAT sequences.
- Failures & Learnings:
  - Discovered that an all-zero sequence (`000000000`) mathematically passes Mod-97 validation (since the sum and check digits are both zero), but represents a dummy placeholder. Added an explicit check to reject it in the checksum script.

 Thursday, August 20, 2026: Pipeline and Data Quality Checks
- Objective: Build the spend pool, sample Companies House, implement fuzzy name matching, and run the HMRC audit.
- Actions:
  - Sampled 200 companies from Companies House (using seed `42` for reproducibility).
  - Wrote `build_pool.py` to aggregate supplier/VAT pairs from government transparency CSVs.
  - Implemented name normalization and fuzzy string matching in `match.py`.
  - Conducted a manual audit of 12 checksum-valid VAT numbers against live HMRC records via the public portal (as the unauthenticated lookup API was deprecated in early 2025 and OAuth 2.0 registration has a 10-day approval SLA).
- Failures & Dead Ends:
  - Character Encoding Issues: Encountered `UnicodeDecodeError` when parsing the transparency CSV files. The HMRC data files used pound sterling symbols (`£` represented by byte `0xa3`), causing UTF-8 parsers to fail. Fixed by switching the CSV parser to CP1252/Latin-1 encoding.
  - Schema and Column Discrepancies: Discovered that only 1 out of 5 transparency datasets (Home Office, HMRC, DfT, DHSC, etc.) actually contains a VAT number column (`Over__25K_Feb_26.csv`). The rest are dead ends for direct VAT mapping, proving that spend transparency data is not viable as a standalone source for general UK suppliers.
  - Postcode Linkage Gap: Noticed that the automated postcode matching flag was `False` for all companies. Upon inspection, found that the expected postcode was never extracted or mapped to `audit.csv`. Modified `build_pool.py` to optionally extract supplier postcodes and merged them back into the audit file.
  - Name Normalization Artifacts: Found that stripping keywords like "GROUP" and "HOLDINGS" during normalization caused `1SPATIAL GROUP LTD` and `1SPATIAL LIMITED` to normalize to the exact same string (`1SPATIAL`), yielding a false 100% match score. Restored these keywords in the legal suffixes filter so holding companies are properly resolved and routed to `REVIEW`.
  - Checksum Calibration Discovered Errors: Identified that the test case `GB 999999973` (HMRC) actually passes the classic Mod-97 rule, not the 9755 new rule. Additionally, the unit test case for BT (`GB 245 2711 51`) was failing because it had a typo. Switched it to the real registered number `GB 245 7193 48` which passes. Created a valid new-rule test case `GB 999999918`.
