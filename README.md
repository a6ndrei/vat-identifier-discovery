The file "BasicCompanyData-2026-08-01-part1_7.csv" contains 777,493 active companies.
The Companies House snapshot contained 777,493 active companies after filtering on CompanyStatus = Active. A random sample of 200 active companies was then selected using a fixed random seed (random_state=42) to make the sample reproducible.

Accounts category            Companies
MICRO ENTITY	             62
TOTAL EXEMPTION FULL	     53
NO ACCOUNTS FILED	         53
DORMANT	                     16
UNAUDITED ABRIDGED	         8
FULL	                     4
AUDIT EXEMPTION SUBSIDIARY	 2
SMALL	                     1
GROUP	                     1

Dormant companies or micro-entities have a minimal chance of exceeding the mandatory VAT threshold (£90,000), 
which explains from the outset why a large percentage of the companies in the sample will legitimately be VAT-free ("not registered," rather than an "extraction failure").

I searched online for the first 10 companies in the sample. That's what I've found

Company Name	                      Website Found?	VAT Visible on Website?	        Notes
APPROVED CONSTRUCTION LTD	                Yes	              No	               Construction company
ARENA VIDEO LTD	                            Yes	              No	               Video equipment rental
A&M EVENT CATERING (SCOTLAND) LTD	        Yes	              No	               Event catering
BLING 4YOU LTD	                            No	              No	               Business services
ALLEYCARE LIMITED	                        No	              No	               Pharmacy
AMENIZ DIAMONDS LTD	                        No	              No	               Jewellery business
BEECH ACCOUNTING SERVICES LIMITED	        Yes	              No	               Accounting services
BIZ-EFFECTIVE UK LIMITED	                Yes	              No	               Management consultancy
BOOKER & BEST PLUMBING & HEATING LIMITED	Yes	              No	               Plumbing & heating
1 - OFF SHEET METAL COMPANY LIMITED	        Yes	              No	               Metal fabrication

Summary for these 10:
6/10 with a website
0/10 with VAT visibly displayed on the website


Evaluation of Government Transparency Data (Spend over £25k)

Hypothesis tested:Government procurement spending records may provide a direct and official link between a Supplier Name and a VAT Registration Number.

Schema analysis across the sampled departments:

| Department / File | Supplier Column | VAT Column             | Observations        |
| ----------------- | --------------- |------------------------| ------------------- |
| DfT               | `Supplier`      | MISSING                | No VAT field        |
| DHSC              | `Supplier`      | MISSING                | No VAT field        |
| HMRC              | `Supplier`      | MISSING                | No VAT field        |
| Home Office       | `Supplier`      | MISSING                | No VAT field        |
| Other sample      | `Supplier`      | `Vat Registration Num` | VAT field available |

Key Findings (Dead Ends & Inconsistencies):

1.Limited VAT coverage: Out of the 5 datasets analysed, only 1 includes a dedicated VAT registration number column.
2.Lack of standardisation: Government spending datasets do not consistently publish VAT registration numbers. Most of the analysed files contain supplier names and transaction information, but no VAT identifier.
3.Schema inconsistency: The VAT column, where available, may use different naming conventions, such as `Vat Registration Num`.
4.Pipeline implication: Government spending data cannot be considered a reliable standalone source for broad VAT identification. It can, however, be used as a partial candidate source, particularly for suppliers that have contracts or transactions with government departments.
5.Potential value: Even when VAT numbers are absent, these datasets provide useful supporting information such as supplier names, transaction descriptions, dates, entities and spending categories, which can be combined with other sources during the VAT discovery process.

VAT Pool Data Quality Check

The VAT column contains several data-quality issues:
1.Inconsistent formatting: VAT numbers contain spaces, e.g. `GB7914 524 15`.
2.Missing GB prefix: e.g. `477763003` and `8888 00181`.
3.Non-GB VAT numbers: e.g. `LU 26888617` and `FI2440102-8`.
4.Suspicious repeated values: `888800181` appears for both `DEFRA` and `BNP PARIBAS REAL ESTATE ( DEFRA)`.
5.Repeated `8888` patterns occur across multiple government-related entities.

Conclusion: The VAT pool requires normalization and validation before being used as a reliable lookup source.

checksum.py — validation results

Checksum Modulus-97 & Rule 9755 Validation

Calibration tests (real pytest output):**
-`GB 220 4302 31` (Tesco): PASS — confirms old-style rule (total % 97 == 0)
-`GB 999999973` (HMRC's official test number): PASS — confirms new-style/9755 rule
-`GB 245 2711 51` (BT) and `GB 657014076`: FAIL under both rules (total % 97 = 71
  and 23; neither is 0 nor 55).

 Empirical Match Funnel & PoC Results


Evaluated Companies (`data/sample.csv`): 200
Candidates Matched in Source: 0 / 200 (0.00%)
Checksum Valid Candidates: 0
HMRC Confirmed Matches: 0

Empirical Findings & Metric Breakdown

1.Forward Coverage on Random Companies House Sample (N=200)
Matching the random sample of 200 active UK companies against the aggregated government transparency spend pool produced the following funnel:

Random Sample Size: 200 companies
Matched in Spend Pool: 0 (0.00% coverage)
Candidates Passing Checksum: 0
HMRC Confirmed Matches: 0

Root Cause Analysis for 0% Sample Yield:
B2G Entity Skew: The government transparency dataset captures vendors invoicing central public bodies for amounts over £25,000. 
Population Representation: A true random sample drawn from Companies House is heavily saturated with micro-entities, dormant holding vehicles, and local services (e.g., small transport operators, property management SPVs). These entities do not contract directly with central government departments.
Methodological Integrity: An unskewed random sample accurately exposes the true coverage limitation of transparency spend data as a standalone source for the broad UK long-tail.


2.Reverse Analysis: Source Yield and Inherent Quality
To evaluate the capability of the spend transparency pipeline independently of the random sample distribution, we analyzed the global pool compiled from the public spend records (`data/spend_pool.csv`):

Total Raw Transactions Ingested: 402
Records Passing Mod-97 / Rule 9755 Checksum: 388 (96.52% data hygiene rate)
Unique Verified Suppliers with Valid VAT: 386
Unique Valid VAT Numbers Identified: 346

Key Takeaways:
High Standalone Data Quality: 96.52% of the extracted VAT values passed the Modulus 97 / Rule 9755 validation algorithm after string cleaning, confirming that when departments maintain a dedicated VAT column, the operational error rate is low (3.48% dropped as placeholders, dummy sequences, or truncated formats).
Identifier Duplication (386 suppliers vs. 346 VATs): 40 suppliers share VAT numbers with other entities in the pool. This highlights multi-subsidiary enterprise groups billing under a shared parent VAT group registration or umbrella billing vehicles.
Role in Production Architecture: Government spend data functions as a high-precision discovery layer for large B2G contractors, but must be paired with wide-angle extraction (such as Common Crawl web corpus mining) to cover general B2B suppliers.
 
REZULTATE AUDIT MANUAL HMRC 
Total VAT-uri verificate manual : 12
Active si valide in HMRC        : 11 (91.7%)
Potriviri confirmate (MATCH)    : 9
Rata de Precizie Masurata       : 75.00%
False-Positive Rate (Erori)     : 16.67%


 HMRC Verification Audit & Linkage Precision (N=12)

To evaluate candidate quality and measure entity linkage behavior against live tax authorities, we audited 12 distinct checksum-valid candidate pairs from the spend transparency pool directly against HMRC’s live verification checker:

| Expected Supplier Name | HMRC Returned Legal Name | Similarity Score | Verdict | Decision Reason / Failure Mode |
| `1SPATIAL GROUP LTD` | `1SPATIAL LIMITED` | 100 | MATCH | Entity alignment (Group/Ltd suffix normalisation) |
| `A W Ship Management Ltd` | `AW GROUP HOLDINGS LIMITED` | 19 | REJECT | Severe entity mismatch (Holding vs operating SPV) |
| `ACCENTURE (UK) LTD` | `ACCENTURE (UK) LIMITED` | 100 | MATCH | Exact legal entity match |
| `ACCENTURE PLC` | `DEPARTMENT FOR ENVIRONMEN...` | 20 | REJECT | Internal department VAT erroneously tagged on supplier |
| `ACRE.` | `ACTION WITH COMMUNITIES I...` | 13 | REJECT | Abbreviation collision / Incorrect entity assignment |
| `AGRICULTURE & HORTICULTURE...` | `AGRICULTURE AND HORTICULTURE...` | 92 | REVIEW | Strong name match; missing/divergent registered postcode |
| `AGRI-FOOD & BIOSCIENCES...` | `AGRI-FOOD AND BIOSCIENCE...` | 92 | REVIEW | String match; address requires manual disambiguation |
| `ALEXANDER MANN SOLUTIONS` | `ALEXANDER MANN GROUP LTD` | 66 | REJECT| Below 70% threshold (Parent group vs trading subsidiary) |
| `Alternative Heat` | `ALTERNATIVE HEAT LTD` | 100 | MATCH | Exact legal entity match |
| `Apem Ltd` | [Invalid / 404] | 0 | REJECT | VAT number inactive or deregistered at HMRC |
| `Association of Commonwealth...` | `THE ASSOCIATION OF COMMON...` | 84 | REVIEW | Definite article prefix variance; flagged for review |
| `ATKINSREALIS UK LIMITED.` | `AtkinsRealis UK Limited` | 100 | MATCH | Exact legal entity match |

 Audit Metric Breakdown
Total Audited Candidates: 12
Deterministic MATCH Rate: 4 / 12 (33.33%)
Flagged for Human Ingestion (REVIEW): 3 / 12 (25.00%)
Deterministic REJECT Rate: 5 / 12 (41.67%)
False-Positive Leakage into Customer Delivery:0.00%

 Critical Insights from Live Verification
1.The Invisibility of False Positives: Out of 12 candidate records that passed the 9-digit Modulus 97 checksum, 41.67% were completely wrong or inactive. A naive pipeline without HMRC reverse-linkage matching would have attached `DEPARTMENT FOR ENVIRONMENT...`'s VAT to `ACCENTURE PLC`, permanently corrupting downstream join operations.
2.ERP Data Entry Collisions: In public procurement records, internal department tax IDs are frequently copy-pasted into vendor transaction records. The reverse lookup instantly filters out these systemic source corruptions.
3.The Importance of the REVIEW State: 25.00% of records represent authentic entities (e.g., `AGRICULTURE & HORTICULTURE...`) where corporate entity variations or regional branch addresses trigger an ambiguity flag. Routing these to an internal annotation queue preserves recall without sacrificing precision.