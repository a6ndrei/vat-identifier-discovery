 UK Company VAT Discovery Pipeline

This project evaluates the viability of discovering and validating UK Value Added Tax (VAT) registration numbers for UK companies using public government spending transparency datasets and algorithmic validation.

 How to Run the Pipeline
1. repare the Data: Download the Companies House active companies snapshot (see instructions below) and place it in the `data/` directory.
2. Build the Spend Pool: Run `python src/build_pool.py` to aggregate supplier and VAT pairs from files in `data/transparency/`.
3. Extract Sample Candidates: Run `python src/sample.py` to generate the 200 random companies from Companies House, then run `python src/extract.py` to search for matches in the spend pool.
4. Evaluate the Metrics: Run `python src/calculate_metrics.py` to compute sample coverage and source yield.
5. Run the Automated Linkage Audit: Run `python src/match.py` to execute the postcode-aware name matching algorithm on the audited set.
6. Evaluate the Audit: Run `python src/evaluate_audit.py` to output matching statistics.



 Companies House Data Setup
The full Companies House snapshot (`BasicCompanyData-2026-08-01-part1_7.csv`) is not committed in this repository due to its large size (~100+ MB).
To set it up:
1. Download the latest "Basic Company Data" CSV snapshot from the Companies House bulk data service: [Companies House bulk data](http://download.companieshouse.gov.uk/en_output.html).
2. Save the CSV file as `data/BasicCompanyData-2026-08-01-part1_7.csv` in your workspace before running the pipeline.



 Part 1: Companies House Sampling Analysis

The Companies House snapshot contained 777,493 active companies after filtering on `CompanyStatus = Active`. A random sample of 200 active companies was selected using a fixed random seed (`random_state=42`) for reproducibility.

 Accounts Category Distribution in Sample (N=200)

| Accounts Category | Companies |
| :--- | :---: |
| MICRO ENTITY | 62 |
| TOTAL EXEMPTION FULL | 53 |
| NO ACCOUNTS FILED | 53 |
| DORMANT | 16 |
| UNAUDITED ABRIDGED | 8 |
| FULL | 4 |
| AUDIT EXEMPTION SUBSIDIARY | 2 |
| SMALL | 1 |
| GROUP | 1 |

Dormant companies and micro-entities make up the vast majority of the sample. These entities have a minimal chance of exceeding the mandatory VAT registration threshold (£90,000), which explains why a large percentage of the companies in the sample are legitimately not registered for VAT.

Manual Verification of First 10 Sampled Companies

I searched online for the first 10 companies in the sample:

| Company Name | Website Found? | VAT Visible? | Notes |
| :--- | :---: | :---: | :--- |
| APPROVED CONSTRUCTION LTD | Yes | No | Construction services |
| ARENA VIDEO LTD | Yes | No | Video equipment rental |
| A&M EVENT CATERING (SCOTLAND) LTD | Yes | No | Event catering |
| BLING 4YOU LTD | No | No | Business services |
| ALLEYCARE LIMITED | No | No | Local pharmacy |
| AMENIZ DIAMONDS LTD | No | No | Jewellery business |
| BEECH ACCOUNTING SERVICES LIMITED | Yes | No | Accounting services |
| BIZ-EFFECTIVE UK LIMITED | Yes | No | Management consultancy |
| BOOKER & BEST PLUMBING & HEATING LIMITED | Yes | No | Plumbing & heating services |
| 1 - OFF SHEET METAL COMPANY LIMITED | Yes | No | Metal fabrication |

Summary for these 10:
- 6/10 have an active website.
- 0/10 display their VAT registration number on their website.



 Part 2: Government Transparency Data Evaluation

I analyzed government procurement spending records (transactions over £25,000) to see if they provide a reliable mapping between Supplier Name and VAT Registration Number.

 Schema Analysis Across Sampled Departments

| Department / File | Supplier Column | VAT Column | Observations |
| :--- | :--- | :--- | :--- |
| Department for Transport (DfT) | `Supplier` | MISSING | No VAT field in schema |
| Department of Health & Social Care (DHSC) | `Supplier` | MISSING | No VAT field in schema |
| HMRC | `Supplier` | MISSING | No VAT field in schema |
| Home Office | `Supplier` | MISSING | No VAT field in schema |
| Over £25K Feb 26 (Other) | `Supplier` | `Vat Registration Num` | Dedicated VAT field available |

 Key Findings on Transparency Data
1. Limited VAT Coverage: Out of the 5 datasets analysed, only 1 includes a dedicated VAT registration number column.
2. Lack of Standardization: Government spending datasets do not consistently publish VAT registration numbers.
3. Data Quality Issues: The VAT column in `Over__25K_Feb_26.csv` contains spaces (e.g. `GB7914 524 15`), missing prefixes (e.g. `477763003`), non-GB numbers, and repeated dummy placeholders (e.g. `888800181` appearing for DEFRA, BNP Paribas, Ricardo AEA, and CEFAS).
4. Pipeline Implication: Government spending data cannot serve as a reliable standalone source for broad VAT discovery, but it can act as a partial candidate pool for large B2G contractors.



 Part 3: Checksum Validation Calibration

I test and validate VAT registration numbers using the weighted Modulus-97 and Rule 9755 validation algorithms. The calibration results are as follows:
- Tesco Stores Ltd (`GB 220 4302 31`): PASS — passes classic Modulus-97 (weighted sum + check digits is a multiple of 97).
- HMRC Official Test Number (`GB 999999973`): PASS — passes classic Modulus-97 (weighted sum 315 + 73 = 388, which is 4 * 97).
- BT Group plc (`GB 245 7193 48`): PASS — BT's real registered VAT number passes the classic Mod-97 check. (Note: Previous testing used an incorrect VAT number `GB 245 2711 51` which was failing because of typos).
- Rule 9755 Test Case (`GB 999999918`): PASS — passes the new-style/9755 check digit rule introduced for newer VAT registrations (weighted sum 315 + 18 + 55 = 388, which is 4 * 97).
- All-Zeros Sequence (`000000000`): FAIL — rejected by the validator to prevent dummy database records from being classified as valid.



Part 4: HMRC Verification & Linkage Calibration

 HMRC API Verification Constraints
To calibrate our matching pipeline and measure entity linkage precision against official registration records, we verified a target subset of 12 candidate pairs. 

In a production environment, this check would run programmatically. However, for this zero-budget feasibility study, we chose a targeted audit due to real-world infrastructure constraints:
1. Legacy API Deprecation: HMRC permanently retired the open-access, unauthenticated VAT lookup API endpoint (`/check-vat-number/lookup`) on 17 February 2025.
2. Access Requirements: Programmatic queries now require the HMRC VAT API v2, which mandates registering an organization application on the HMRC Developer Hub, configuring OAuth 2.0 authentication, and waiting for production credentials approval (typically a 10-business-day SLA).
3. Audit Strategy: To validate the PoC immediately without administrative overhead, the 12 checksum-valid candidates were adjudicated by cross-referencing their registry details against HMRC's live public web portal.

 Divergence Analysis (25% of cases)

A comparison of the automated matching pipeline (`data/matches.csv`) against manual human review (`data/audit.csv`) across the 12 audited cases reveals that they disagree on 3 out of 12 records (25%).

| Supplier Name (Transparency Pool) | HMRC Returned Legal Name | Fuzzy Name Score | Postcode Match | Automated Verdict | Manual Verdict | Cause of Divergence                                                                                                                                                                 |
| :--- | :--- | :---: | :---: | :---: | :---: |:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `ACRE.` | `ACTION WITH COMMUNITIES IN RURAL ENGLAND` | 13 | False | REJECT | MATCH | **Acronym Resolution**: "ACRE" is a direct acronym of the target entity. Fuzzy string similarity cannot resolve acronyms.                                                           |
| `ALEXANDER MANN SOLUTIONS LIMITED (AMS)` | `ALEXANDER MANN GROUP LTD` | 62 | True | REVIEW | MATCH | **Subsidiary-to-Parent Linkage**: The company is an operating subsidiary of the parent group. The name similarity (62) falls below the threshold, but the postcode matches exactly. |
| `AGRICULTURE & HORTICULTURAL DEVELOPMENT BOARD` | `AGRICULTURE AND HORTICULTURE DEVELOPMENT BOARD` | 92 | False | REVIEW | MATCH | **Multi-site Office Address: The entities are identical, but they use different office locations (CV8 2TL vs CV3 4PE), causing the postcode check to fail.                          |

 Implications for Annotation Teams at Scale
1. Acronym & Alias Dictionary: A naive fuzzy matching system will discard abbreviations and acronyms (like ACRE), causing a high false-negative rate. Teams must maintain a synonym/alias map.
2. Corporate Hierarchy Mapping: Mismatches between subsidiary trading entities and parent holding groups are common. Postcode matching helps link them, but manual review or corporate structure data is required to handle these correctly.
3. Address Variations: Large organizations register VAT under a single corporate group address but invoice under local branch postcodes. Rejecting matches solely on postcode mismatch is too strict; a "REVIEW" queue is essential.

 Linkage Quality & False-Positive Rate
- Manual Verification: Out of the 4 accepted matches generated by the automated pipeline (Accenture UK, Alternative Heat, Association of Commonwealth Universities, AtkinsRealis), manual review confirmed 100% precision (0 false positives).
- Statistical Note: 0 out of 4 accepted matches were contradicted on manual verification. However, N=4 is too small to sustain a statistical rate. To establish a reliable error rate for production use, hundreds of independently adjudicated cases would need to be reviewed.



 Part 5: Empirical Pipeline Metrics

Below is the summary of the metrics generated by the pipeline execution:


          UK COMPANY VAT DISCOVERY - PIPELINE METRICS

1. FORWARD FUNNEL (Random Companies House Sample)
  [Stage 1] Companies House Active Sample  : 200 (100.0%)
  [Stage 2] Matched in Spend Data Pool     : 0 (0.00%)
  [Stage 3] Passing Checksum (Mod-97/9755) : 0 (0.00%)
  [Stage 4] HMRC Validated Matches         : 0 (0.00%)

2. REVERSE DISCOVERY POTENTIAL (Transparency Spend Pool)
  Total Ingested Transaction Records       : 402
  Unique Verified Suppliers with Valid VAT  : 388 (96.52% checksum hygiene rate)
  Unique Valid VAT Numbers Identified      : 346

3. HMRC LINKAGE AUDIT METRICS (N=12)
  Audited Candidates (N)                   : 12
  HMRC Confirmed Direct Match (MATCH)      : 5 (41.67%)
  Ambiguous / Review Required (REVIEW)     : 4 (33.33%)
  Mismatch or Inactive Dropped (REJECT)    : 3 (25.00%)




 Part 6: Ingestion Economics & Bottlenecks

 Cost Estimation per Supplier
I estimate the processing cost at approximately $0.005 per enriched supplier, derived from the following assumptions:
1. Common Crawl Processing (AWS Athena):
   - A single Common Crawl WET dataset archive contains ~120 TB of plaintext web content.
   - Using AWS Athena (priced at $5 per TB scanned), scanning the entire corpus would cost $600.
   - By pre-filtering crawls to target only `.co.uk` and `.uk` domains (which account for roughly 8% of the domains, or ~10 TB of content), scan costs are reduced to $50 per crawl.
   - For an expected yield of ~60,000 active companies with extractable VAT numbers per crawl, this averages $0.0008 per supplier in raw compute costs.
2. Search Engine Fallback API**: A fallback query for domain discovery using commercial search APIs is estimated at $0.003 per supplier.
3. Database and Entity Matching Compute**: Estimated at $0.001 per supplier.

 Primary Bottlenecks
- Virtual Registered Offices**: Thousands of distinct UK firms share identical formation postcodes (e.g., standard London accounting hubs). Address matching alone degrades; exact or normalized legal entity name matching must take precedence.
- Trading Names vs. Legal Entities**: Discrepancies between public trading styles and Companies House registered names require alias indexing and abbreviation dictionaries.



Part 7: Debate Topics

 1. Brute-Forcing HMRC via Modulus-97 Combinations
UK VAT numbers use a 9-digit format with a weighted Modulus-97 / Rule 9755 check digit, reducing the candidate search space by roughly 97x (~10.3 million combinations out of 10^9).
Why this fails as a commercial strategy:
1. Terms of Service Violation: Firing millions of speculative requests violates HMRC API fair use policies and triggers IP blacklisting.
2. Unresolved Entity Linkage: HMRC returns legal names and addresses, but not the Companies House CRN. Resolving millions of unstructured entity names against the corporate registry remains a major challenge.
3. Role of Checksum: Algorithmic validation serves strictly as an inexpensive pre-filter to drop malformed input before incurring network overhead, not as an enumeration mechanism.

 2. Dataset Freshness & Lifecycle Management
- Ingest monthly Companies House snapshot diffs to track dissolved, merged, or liquidating entities.
- Establish a 90-day Time-To-Live (TTL) on cached HMRC confirmations. Re-query HMRC periodically; if a previously valid VAT returns `404 NOT_FOUND`, mark the status as `DEREGISTERED`.

 3. Quality Assurance Without Complete Ground Truth
- Precision: Fully measurable. Any candidate verified by HMRC whose returned legal name matches the Companies House registration with high confidence (ge 80%) has near-zero false-positive risk.
- Recall: Unmeasurable nationally without access to confidential tax audit data. It is mitigated by tracking multi-source agreement (e.g., Common Crawl and Spend Data yielding the same VAT independently).
- Golden Dataset: Maintain a human-annotated baseline of 1,000 diverse suppliers across standard SIC codes to monitor precision drift on entity matching algorithms.

 4. Sources Excluded from Commercial Delivery
- Unvetted Third-Party B2B Directories: Aggregator scrapers frequently publish unverified or legacy VAT numbers.
- Hard Rule: Any candidate identifier that cannot be validated directly against HMRC returning aligned legal entity metadata is dropped from customer output.



 Beyond the UK: Market Comparison (Germany)

- Discovery: Germany (DE) is substantially easier due to statutory Impressum obligations (§ 5 DDG), requiring commercial domains to publish their `USt-IdNr` (`DE` + 9 digits) in a standardized section.
- Verification: Harder than in the UK. Verification runs via EU VIES, which for German VAT numbers frequently returns a binary `VALID / INVALID` state without returning the registered company name or address.
- Pipeline Adaptability: While web extraction is more reliable in Germany due to predictable Impressum layouts, confirmation requires alternative entity validation heuristics because the verification layer does not provide rich company details.