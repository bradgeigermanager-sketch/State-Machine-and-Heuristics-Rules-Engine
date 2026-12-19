Here it is — full seed graph, in the same copy-paste format as the MMORPG file. Drop each block into its own file, or keep it all in one `.md` like the original.

File name suggestion: `overview_network_gaap_graph_1.md`

---

## 1. `nodes.csv`

```csv
id,name,type,system,definition,source_url,aliases,see_also
g001,GAAP,System,Authority,"Generally Accepted Accounting Principles. The US framework for financial reporting, set by FASB.",https://www.fasb.org,US GAAP,g002;g005;g008
g002,FASB,Actor,Authority,"Financial Accounting Standards Board. Sets US GAAP.",https://www.fasb.org,Financial Accounting Standards Board,g001;g005;g009
g003,SEC,Actor,Authority,"Securities and Exchange Commission. Requires public companies to follow GAAP.",https://www.sec.gov,Securities and Exchange Commission,g001;g095
g004,AICPA,Actor,Authority,"American Institute of CPAs. Professional body; historically set standards before FASB.",https://www.aicpa.org,American Institute of CPAs,g002;g096
g005,ASC,System,Authority,"Accounting Standards Codification. Single authoritative source of US GAAP, organized by Topic.",https://asc.fasb.org,Codification,g001;g002;g009
g006,IFRS,System,Authority,"International Financial Reporting Standards. Principles-based framework set by IASB, used outside the US.",https://www.ifrs.org,International Financial Reporting Standards,g007;g104;g105
g007,IASB,Actor,Authority,"International Accounting Standards Board. Sets IFRS.",https://www.ifrs.org,International Accounting Standards Board,g006
g008,Conceptual Framework,System,Authority,"FASB blueprint: objectives, qualitative characteristics, elements, recognition/measurement. Guides standard-setting, not itself a standard.",https://www.fasb.org,Concepts Statements,g002;g024;g025
g009,ASU,Event,Authority,"Accounting Standards Update. FASB mechanism for amending the ASC.",https://www.fasb.org,Accounting Standards Update,g002;g005
g010,Regularity,Principle,Principles,"Adhere to GAAP rules as standard, on a regular basis.",https://www.fasb.org,Principle of Regularity,g011;g013
g011,Consistency,Principle,Principles,"Apply the same standards throughout reporting; disclose any changes.",https://www.fasb.org,Principle of Consistency,g013;g026
g012,Sincerity,Principle,Principles,"Provide an accurate and impartial depiction of financial state.",https://www.fasb.org,Principle of Sincerity,g025;g033
g013,Permanence of Methods,Principle,Principles,"Use consistent procedures for all reports.",https://www.fasb.org,Principle of Permanence,g010;g011
g014,Non-Compensation,Principle,Principles,"Do not net positives against negatives to hide either. Report gross.",https://www.fasb.org,Principle of Non-Compensation,g038
g015,Prudence,Principle,Principles,"Do not overstate assets/income, do not understate liabilities/expenses. Aka Conservatism.",https://www.fasb.org,Prudence; Conservatism,g040;g084
g016,Continuity,Principle,Principles,"Assume the business will continue. Same idea as Going Concern, stated as a principle.",https://www.fasb.org,Principle of Continuity,g021
g017,Periodicity,Principle,Principles,"Divide activity into discrete reporting periods.",https://www.fasb.org,Principle of Periodicity,g023
g018,Materiality,Principle,Principles,"Only worry about items big enough to change a user decision.",https://www.fasb.org,Materiality Principle,g024;g099
g019,Utmost Good Faith,Principle,Principles,"Act honestly and in good faith in reporting.",https://www.fasb.org,Principle of Utmost Good Faith,g012;g033
g020,Economic Entity Assumption,Assumption,Framework,"Business is separate from its owners. Do not commingle personal and business transactions.",https://www.fasb.org,Separate Entity; Business Entity,g065;g051
g021,Going Concern Assumption,Assumption,Framework,"Assume business will continue operating indefinitely, unless evidence says otherwise.",https://www.fasb.org,Going Concern,g016;g101;g035
g022,Monetary Unit Assumption,Assumption,Framework,"Record only what can be expressed in a stable monetary unit; ignore inflation effects.",https://www.fasb.org,Monetary Unit; Stable Dollar,g065
g023,Periodicity Assumption,Assumption,Framework,"Divide indefinite business life into artificial periods (month, quarter, year) for reporting.",https://www.fasb.org,Periodicity Assumption,g017;g066
g024,Relevance,Characteristic,Framework,"Capable of making a difference in user decisions.",https://www.fasb.org,Relevance,g030;g031;g018
g025,Faithful Representation,Characteristic,Framework,"Depicts economic phenomenon completely, neutrally, free from error.",https://www.fasb.org,Faithful Representation,g032;g033;g034
g026,Comparability,Characteristic,Framework,"Can be compared across periods and across entities.",https://www.fasb.org,Comparability,g011;g027
g027,Verifiability,Characteristic,Framework,"Independent observers could reach consensus it faithfully represents.",https://www.fasb.org,Verifiability,g025
g028,Timeliness,Characteristic,Framework,"Available in time to influence decisions.",https://www.fasb.org,Timeliness,g024
g029,Understandability,Characteristic,Framework,"Classified and presented clearly for reasonably knowledgeable users.",https://www.fasb.org,Understandability,g069
g030,Predictive Value,Component,Framework,"Helps forecast future outcomes.",https://www.fasb.org,Predictive Value,g024
g031,Confirmatory Value,Component,Framework,"Provides feedback confirming/correcting prior expectations.",https://www.fasb.org,Confirmatory Value,g024
g032,Completeness,Component,Framework,"Includes all necessary information, no material omission.",https://www.fasb.org,Completeness,g025
g033,Neutrality,Component,Framework,"Free from bias in selection/presentation.",https://www.fasb.org,Neutrality,g025;g012
g034,Free From Error,Component,Framework,"No errors/omissions in the process, not perfectly accurate.",https://www.fasb.org,Free From Error,g025
g035,Historical Cost Principle,Principle,Measurement,"Record assets at original acquisition cost, not current market value.",https://www.fasb.org,Historical Cost,g021;g085
g036,Revenue Recognition Principle,Principle,Measurement,"Recognize revenue when earned / performance obligation satisfied, not just when cash arrives.",https://www.fasb.org,Revenue Recognition,g086;g092
g037,Matching Principle,Principle,Measurement,"Match expenses to revenues they helped generate, in same period.",https://www.fasb.org,Matching Principle,g036;g052;g053
g038,Full Disclosure Principle,Principle,Reporting,"Disclose all material information in statements + footnotes.",https://www.fasb.org,Full Disclosure,g069;g018
g039,Cost-Benefit Constraint,Constraint,Framework,"Benefits of reporting must exceed costs of providing it.",https://www.fasb.org,Cost-Benefit,g024;g025
g040,Conservatism,Constraint,Framework,"When in doubt, choose less optimistic treatment.",https://www.fasb.org,Conservatism,g015;g084
g041,Accounting Equation,System,Mechanics,"Assets = Liabilities + Equity.",https://www.fasb.org,A = L + E,g049;g050;g051;g065
g042,Double-Entry,System,Mechanics,"Every transaction affects >=2 accounts; total debits = total credits.",https://www.fasb.org,Double-Entry Bookkeeping,g043;g044;g045
g043,Debit,Mechanic,Mechanics,"Left-side entry. Increases Assets/Expenses/Dividends, decreases Liabilities/Equity/Revenue.",https://www.fasb.org,Dr,g042;g045
g044,Credit,Mechanic,Mechanics,"Right-side entry. Increases Liabilities/Equity/Revenue, decreases Assets/Expenses.",https://www.fasb.org,Cr,g042;g045
g045,Journal Entry,Event,Mechanics,"Vector of debits + credits summing to zero, recording one economic event.",https://www.fasb.org,Journal Entry,g042;g046
g046,General Ledger,System,Mechanics,"Master record of all accounts and balances.",https://www.fasb.org,GL; Ledger,g045;g047;g048
g047,Trial Balance,Metric,Mechanics,"List of all ledger balances; debits must equal credits.",https://www.fasb.org,Trial Balance,g046;g065;g066
g048,Chart of Accounts,System,Mechanics,"Numbered list of all accounts in the ledger.",https://www.fasb.org,COA,g046
g049,Asset,Element,Elements,"Resource controlled by entity, expected future economic benefit.",https://www.fasb.org,Asset,g041;g065
g050,Liability,Element,Elements,"Present obligation, expected future sacrifice.",https://www.fasb.org,Liability,g041;g065
g051,Equity,Element,Elements,"Residual interest: Assets - Liabilities.",https://www.fasb.org,Equity; Owners Equity,g041;g065;g068
g052,Revenue,Element,Elements,"Increases in equity from operations, not owner contributions.",https://www.fasb.org,Revenue; Sales,g066;g070
g053,Expense,Element,Elements,"Decreases in equity from operations, not distributions.",https://www.fasb.org,Expense,g066;g070
g054,Gain,Element,Elements,"Increase in equity from peripheral / incidental transactions.",https://www.fasb.org,Gain,g052
g055,Loss,Element,Elements,"Decrease in equity from peripheral / incidental transactions.",https://www.fasb.org,Loss,g053
g056,Cash,Account,Elements,"Most liquid asset.",https://www.fasb.org,Cash,g049;g067
g057,Accounts Receivable,Account,Elements,"Amounts owed by customers.",https://www.fasb.org,AR; Receivables,g049;g052
g058,Inventory,Account,Elements,"Goods held for sale.",https://www.fasb.org,Inventory,g049;g078;g079;g080
g059,PPE,Account,Elements,"Property Plant & Equipment. Long-lived tangible assets.",https://www.fasb.org,PP&E; Fixed Assets,g049;g082;g089
g060,Accounts Payable,Account,Elements,"Amounts owed to suppliers.",https://www.fasb.org,AP; Payables,g050
g061,Accrued Liability,Account,Elements,"Expense incurred, not yet paid.",https://www.fasb.org,Accrued Liability,g050;g074
g062,Deferred Revenue,Account,Elements,"Cash received, revenue not yet earned. A liability.",https://www.fasb.org,Deferred Revenue; Unearned Revenue,g050;g075
g063,Prepaid Expense,Account,Elements,"Cash paid, expense not yet incurred. An asset.",https://www.fasb.org,Prepaid Expense,g049;g075
g064,Accumulated Depreciation,Account,Elements,"Contra-asset: total depreciation charged against PPE.",https://www.fasb.org,Accumulated Depreciation,g059;g082
g065,Balance Sheet,Statement,Reporting,"Snapshot at a point in time: Assets = Liabilities + Equity.",https://www.fasb.org,Statement of Financial Position,g041;g049;g050;g051
g066,Income Statement,Statement,Reporting,"Performance over a period: Revenues - Expenses = Net Income.",https://www.fasb.org,P&L; Statement of Operations,g052;g053;g070
g067,Statement of Cash Flows,Statement,Reporting,"Cash in/out, split into Operating / Investing / Financing.",https://www.fasb.org,Cash Flow Statement,g056
g068,Statement of Stockholders Equity,Statement,Reporting,"Changes in equity: contributions, income, dividends.",https://www.fasb.org,Statement of Equity,g051;g071
g069,Notes to Financial Statements,Statement,Reporting,"Footnotes: policies, contingencies, segment detail. Required by Full Disclosure.",https://www.fasb.org,Footnotes; Notes,g038;g029
g070,Net Income,Metric,Reporting,"Revenues - Expenses for the period.",https://www.fasb.org,Net Income; Net Earnings,g066;g071
g071,Retained Earnings,Metric,Reporting,"Cumulative undistributed earnings.",https://www.fasb.org,Retained Earnings,g068;g070;g077
g072,Accrual Basis,System,Measurement,"Recognize when earned/incurred, regardless of cash timing.",https://www.fasb.org,Accrual Accounting,g036;g037;g074
g073,Cash Basis,System,Measurement,"Recognize when cash moves. NOT GAAP for most entities.",https://www.fasb.org,Cash Basis,g036;g037
g074,Accrual,Mechanic,Measurement,"Revenue/expense recognized before cash.",https://www.fasb.org,Accrual,g072;g076
g075,Deferral,Mechanic,Measurement,"Cash before recognition.",https://www.fasb.org,Deferral,g072;g076
g076,Adjusting Entry,Event,Mechanics,"End-of-period entry to bring accruals/deferrals up to date.",https://www.fasb.org,Adjusting Entry,g074;g075;g047
g077,Closing Entry,Event,Mechanics,"Zero out temporary accounts (Revenue/Expense/Dividends) into Retained Earnings.",https://www.fasb.org,Closing Entry,g071;g052;g053
g078,FIFO,Method,Measurement,"First-In First-Out inventory costing.",https://www.fasb.org,FIFO,g058;g088;g108
g079,LIFO,Method,Measurement,"Last-In First-Out. GAAP only.",https://www.fasb.org,LIFO,g058;g088;g108
g080,Weighted Average,Method,Measurement,"Average cost inventory costing.",https://www.fasb.org,Weighted Average Cost,g058;g088
g081,Lower of Cost or NRV,Method,Measurement,"Write inventory down to Net Realizable Value if lower.",https://www.fasb.org,LCNRV; Lower of Cost or NRV,g058;g084
g082,Depreciation,Mechanic,Measurement,"Allocate PPE cost over useful life.",https://www.fasb.org,Depreciation,g059;g064;g037
g083,Amortization,Mechanic,Measurement,"Same idea for intangibles.",https://www.fasb.org,Amortization,g090;g037
g084,Impairment,Event,Measurement,"Write asset down when carrying value > recoverable amount.",https://www.fasb.org,Impairment,g040;g015;g081
g085,Fair Value,Metric,Measurement,"Price in an orderly market transaction between participants.",https://www.fasb.org,Fair Value,g035
g086,ASC 606,Standard,Standards,"Revenue from Contracts with Customers. Five-step model.",https://asc.fasb.org,ASC 606; Revenue Recognition,g036;g092;g106
g087,ASC 842,Standard,Standards,"Leases. Most leases on balance sheet.",https://asc.fasb.org,ASC 842; Leases,g093;g094;g107
g088,ASC 330,Standard,Standards,"Inventory.",https://asc.fasb.org,ASC 330; Inventory,g058;g078;g079;g080
g089,ASC 360,Standard,Standards,"Property Plant & Equipment.",https://asc.fasb.org,ASC 360; PPE,g059;g082
g090,ASC 350,Standard,Standards,"Intangibles / Goodwill.",https://asc.fasb.org,ASC 350; Goodwill,g083;g084
g091,ASC 718,Standard,Standards,"Stock Compensation.",https://asc.fasb.org,ASC 718; Share-Based Payment,g051
g092,Performance Obligation,Concept,Standards,"Distinct good/service promised in a contract.",https://asc.fasb.org,Performance Obligation,g086;g036
g093,ROU Asset,Account,Standards,"Right-of-Use asset under ASC 842.",https://asc.fasb.org,ROU Asset; Right-of-Use Asset,g087;g065
g094,Lease Liability,Account,Standards,"Obligation to make lease payments under ASC 842.",https://asc.fasb.org,Lease Liability,g087;g065;g050
g095,Audit,System,Assurance,"Independent examination of statements for GAAP conformity.",https://www.aicpa.org,Audit; External Audit,g096;g102
g096,Auditor,Actor,Assurance,"Independent CPA firm performing the audit.",https://www.aicpa.org,Auditor; CPA Firm,g095;g097
g097,Internal Controls,System,Assurance,"Processes to ensure reliable reporting, safeguard assets.",https://www.aicpa.org,Internal Controls; ICFR,g099;g098
g098,SOX,System,Assurance,"Sarbanes-Oxley Act. Requires management + auditor attestation on controls for public companies.",https://www.sec.gov,Sarbanes-Oxley; SOX 404,g097;g003
g099,Material Misstatement,Event,Assurance,"Error/fraud big enough to change a user decision.",https://www.aicpa.org,Material Misstatement,g018;g100
g100,Restatement,Event,Assurance,"Reissuing prior statements corrected for material error.",https://www.aicpa.org,Restatement,g099;g095
g101,Going Concern Warning,Event,Assurance,"Auditor doubt about entity surviving next 12 months.",https://www.aicpa.org,Going Concern Warning; Going Concern Doubt,g021
g102,Unqualified Opinion,Event,Assurance,"Clean opinion: statements fairly presented per GAAP.",https://www.aicpa.org,Unqualified Opinion; Clean Opinion,g095;g001
g103,Qualified Adverse Disclaimer,Event,Assurance,"Opinion variants: exception / not fairly presented / cannot opine.",https://www.aicpa.org,Qualified Opinion; Adverse Opinion; Disclaimer,g095
g104,Rules-Based,Characteristic,Comparison,"GAAP style: detailed, industry-specific rules.",https://www.fasb.org,Rules-Based,g001;g105
g105,Principles-Based,Characteristic,Comparison,"IFRS style: broad principles, more judgment.",https://www.ifrs.org,Principles-Based,g006;g104
g106,IFRS 15,Standard,Comparison,"IFRS revenue. Same five-step model as ASC 606 - substantially converged.",https://www.ifrs.org,IFRS 15; Revenue,g086
g107,IFRS 16,Standard,Comparison,"IFRS leases. Single lessee model.",https://www.ifrs.org,IFRS 16; Leases,g087
g108,IAS 2,Standard,Comparison,"IFRS inventories. FIFO/average only, LIFO banned; write-downs reversible.",https://www.ifrs.org,IAS 2; Inventories,g078;g079;g088
```

## 2. `edges.csv`

```csv
from_id,to_id,relation,strength,evidence_url,notes
g002,g009,ISSUES,5,https://www.fasb.org,FASB issues ASUs
g009,g005,AMENDS,5,https://www.fasb.org,ASU amends ASC
g005,g001,DEFINES,5,https://www.fasb.org,ASC is authoritative GAAP
g003,g001,REQUIRES,5,https://www.sec.gov,SEC requires GAAP for public companies
g008,g002,GUIDES,4,https://www.fasb.org,Framework guides standard-setting; does not override ASC
g020,g065,CONSTRAINS,5,https://www.fasb.org,Only business assets/liabilities on Balance Sheet
g021,g035,JUSTIFIES,4,https://www.fasb.org,Going concern justifies Historical Cost basis
g021,g101,CONFLICTS_WITH,4,https://www.aicpa.org,Going Concern Warning fires when assumption fails
g022,g065,CONSTRAINS,4,https://www.fasb.org,Only dollar-measurable items recorded
g023,g076,REQUIRES,5,https://www.fasb.org,Periodicity requires adjusting entries
g023,g066,REQUIRES,5,https://www.fasb.org,Periodicity requires Income Statement per period
g024,g030,REQUIRES,4,https://www.fasb.org,Relevance requires predictive value
g024,g031,REQUIRES,4,https://www.fasb.org,Relevance requires confirmatory value
g024,g018,REQUIRES,5,https://www.fasb.org,Materiality is entity-specific aspect of relevance
g025,g032,REQUIRES,5,https://www.fasb.org,Faithful Representation requires completeness
g025,g033,REQUIRES,5,https://www.fasb.org,Faithful Representation requires neutrality
g025,g034,REQUIRES,5,https://www.fasb.org,Faithful Representation requires free from error
g024,g025,ARE_REQUIRED_FOR,5,https://www.fasb.org,Without relevance + faithful representation info is not useful
g026,g024,ENHANCES,4,https://www.fasb.org,Comparability enhances usefulness
g027,g025,ENHANCES,4,https://www.fasb.org,Verifiability enhances usefulness
g028,g024,ENHANCES,4,https://www.fasb.org,Timeliness enhances usefulness
g029,g024,ENHANCES,4,https://www.fasb.org,Understandability enhances usefulness
g011,g078,CONSTRAINS,5,https://www.fasb.org,Consistency constrains inventory method choice
g011,g079,CONSTRAINS,5,https://www.fasb.org,Consistency constrains LIFO choice; disclose change
g011,g080,CONSTRAINS,5,https://www.fasb.org,Consistency constrains weighted-average choice
g010,g001,REQUIRES,5,https://www.fasb.org,Regularity requires adhering to GAAP
g012,g025,REQUIRES,5,https://www.fasb.org,Sincerity requires faithful representation
g013,g011,REINFORCES,4,https://www.fasb.org,Permanence reinforces Consistency
g014,g038,REINFORCES,4,https://www.fasb.org,Non-Compensation reinforces Full Disclosure
g015,g049,CONSTRAINS,4,https://www.fasb.org,Prudence constrains asset valuation
g040,g049,CONSTRAINS,4,https://www.fasb.org,Conservatism constrains asset valuation
g016,g021,RESTATES,4,https://www.fasb.org,Continuity restates Going Concern as principle
g017,g023,RESTATES,4,https://www.fasb.org,Periodicity principle restates Periodicity assumption
g035,g049,MEASURES,5,https://www.fasb.org,Historical Cost measures Asset
g035,g085,CONFLICTS_WITH,3,https://www.fasb.org,Historical Cost vs Fair Value - two measurement bases
g036,g092,REQUIRES,5,https://asc.fasb.org,Revenue Recognition requires Performance Obligation
g036,g052,PRODUCES,5,https://asc.fasb.org,Revenue Recognition produces Revenue
g037,g053,REQUIRES,5,https://www.fasb.org,Matching requires Expense in same period as Revenue
g038,g069,REQUIRES,5,https://www.fasb.org,Full Disclosure requires Notes
g039,g024,CONSTRAINS,3,https://www.fasb.org,Cost-Benefit constrains how much relevance to provide
g041,g065,CONSTRAINS,5,https://www.fasb.org,Accounting Equation constrains Balance Sheet
g042,g043,REQUIRES,5,https://www.fasb.org,Double-Entry requires Debit
g042,g044,REQUIRES,5,https://www.fasb.org,Double-Entry requires Credit
g043,g049,INCREASES,5,https://www.fasb.org,Debit increases Asset
g043,g053,INCREASES,5,https://www.fasb.org,Debit increases Expense
g043,g050,DECREASES,5,https://www.fasb.org,Debit decreases Liability
g044,g050,INCREASES,5,https://www.fasb.org,Credit increases Liability
g044,g052,INCREASES,5,https://www.fasb.org,Credit increases Revenue
g044,g049,DECREASES,5,https://www.fasb.org,Credit decreases Asset
g045,g046,POSTS_TO,5,https://www.fasb.org,Journal Entry posts to General Ledger
g046,g047,PRODUCES,5,https://www.fasb.org,General Ledger produces Trial Balance
g047,g065,FEEDS_INTO,5,https://www.fasb.org,Trial Balance feeds Balance Sheet
g047,g066,FEEDS_INTO,5,https://www.fasb.org,Trial Balance feeds Income Statement
g048,g046,DEFINES,5,https://www.fasb.org,Chart of Accounts defines Ledger structure
g066,g070,PRODUCES,5,https://www.fasb.org,Income Statement produces Net Income
g070,g071,FEEDS_INTO,5,https://www.fasb.org,Net Income feeds Retained Earnings
g071,g065,APPEARS_ON,5,https://www.fasb.org,Retained Earnings appears on Balance Sheet
g071,g068,APPEARS_ON,5,https://www.fasb.org,Retained Earnings appears on Statement of Equity
g067,g056,RECONCILES,4,https://www.fasb.org,Cash Flow Statement reconciles Cash
g072,g074,REQUIRES,5,https://www.fasb.org,Accrual Basis requires Accruals
g072,g075,REQUIRES,5,https://www.fasb.org,Accrual Basis requires Deferrals
g073,g036,VIOLATES,5,https://www.fasb.org,Cash Basis violates Revenue Recognition
g073,g037,VIOLATES,5,https://www.fasb.org,Cash Basis violates Matching
g076,g047,UPDATES,5,https://www.fasb.org,Adjusting Entry updates Trial Balance
g077,g071,TRANSFERS_TO,5,https://www.fasb.org,Closing Entry transfers to Retained Earnings
g077,g052,ZEROES,5,https://www.fasb.org,Closing Entry zeroes Revenue
g077,g053,ZEROES,5,https://www.fasb.org,Closing Entry zeroes Expense
g078,g058,MEASURES,5,https://asc.fasb.org,FIFO measures Inventory
g079,g058,MEASURES,5,https://asc.fasb.org,LIFO measures Inventory
g080,g058,MEASURES,5,https://asc.fasb.org,Weighted Average measures Inventory
g081,g058,WRITES_DOWN,4,https://asc.fasb.org,LCNRV writes Inventory down
g082,g059,ALLOCATES,5,https://asc.fasb.org,Depreciation allocates PPE cost
g082,g064,PRODUCES,5,https://asc.fasb.org,Depreciation produces Accumulated Depreciation
g083,g090,ALLOCATES,4,https://asc.fasb.org,Amortization allocates intangibles
g084,g049,WRITES_DOWN,5,https://www.fasb.org,Impairment writes Asset down
g084,g081,TRIGGERS,4,https://www.fasb.org,Impairment can trigger inventory write-down logic
g086,g092,CONTAINS,5,https://asc.fasb.org,ASC 606 contains Performance Obligation
g086,g036,IMPLEMENTS,5,https://asc.fasb.org,ASC 606 implements Revenue Recognition
g087,g093,CREATES,5,https://asc.fasb.org,ASC 842 creates ROU Asset
g087,g094,CREATES,5,https://asc.fasb.org,ASC 842 creates Lease Liability
g088,g058,GOVERNS,5,https://asc.fasb.org,ASC 330 governs Inventory
g089,g059,GOVERNS,5,https://asc.fasb.org,ASC 360 governs PPE
g090,g084,GOVERNS,4,https://asc.fasb.org,ASC 350 governs Goodwill impairment
g091,g051,GOVERNS,4,https://asc.fasb.org,ASC 718 governs Stock Compensation / Equity
g062,g050,IS_A,5,https://www.fasb.org,Deferred Revenue is a Liability
g063,g049,IS_A,5,https://www.fasb.org,Prepaid Expense is an Asset
g061,g050,IS_A,4,https://www.fasb.org,Accrued Liability is a Liability
g057,g049,IS_A,5,https://www.fasb.org,Accounts Receivable is an Asset
g060,g050,IS_A,5,https://www.fasb.org,Accounts Payable is a Liability
g097,g099,PREVENTS,4,https://www.aicpa.org,Internal Controls prevent Material Misstatement
g099,g100,CAUSES,5,https://www.aicpa.org,Material Misstatement causes Restatement
g100,g095,TRIGGERS,4,https://www.aicpa.org,Restatement triggers Audit scrutiny
g096,g102,ISSUES,5,https://www.aicpa.org,Auditor issues Unqualified Opinion if GAAP-conforming
g096,g103,ISSUES,4,https://www.aicpa.org,Auditor issues Qualified/Adverse/Disclaimer otherwise
g098,g097,REQUIRES,5,https://www.sec.gov,SOX requires Internal Controls attestation
g101,g021,VIOLATES,5,https://www.aicpa.org,Going Concern Warning means Going Concern assumption in doubt
g001,g079,ALLOWS,5,https://www.fasb.org,GAAP allows LIFO
g006,g079,PROHIBITS,5,https://www.ifrs.org,IFRS prohibits LIFO
g108,g079,PROHIBITS,5,https://www.ifrs.org,IAS 2 prohibits LIFO
g108,g081,ALLOWS_REVERSAL,4,https://www.ifrs.org,IFRS allows inventory write-down reversal
g001,g081,PROHIBITS_REVERSAL,4,https://www.fasb.org,GAAP prohibits inventory write-down reversal
g086,g106,CONVERGES_WITH,4,https://asc.fasb.org,ASC 606 converges with IFRS 15 - same five-step model
g087,g107,CONFLICTS_WITH,4,https://asc.fasb.org,ASC 842 conflicts with IFRS 16 on lessee model
g104,g001,DESCRIBES,5,https://www.fasb.org,Rules-Based describes GAAP
g105,g006,DESCRIBES,5,https://www.ifrs.org,Principles-Based describes IFRS
g104,g105,CONTRASTS_WITH,5,https://www.fasb.org,Rules-Based contrasts with Principles-Based
g015,g040,IS_SAME_AS,5,https://www.fasb.org,Prudence is same idea as Conservatism - do not double-count
g036,g037,PAIRS_WITH,4,https://www.fasb.org,Revenue Recognition pairs with Matching
g049,g050,CONTRASTS_WITH,4,https://www.fasb.org,Asset contrasts with Liability in equation
g054,g052,IS_A_VARIANT_OF,3,https://www.fasb.org,Gain is variant of Revenue - peripheral
g055,g053,IS_A_VARIANT_OF,3,https://www.fasb.org,Loss is variant of Expense - peripheral
g069,g038,SATISFIES,5,https://www.fasb.org,Notes satisfy Full Disclosure
g028,g024,ENHANCES,3,https://www.fasb.org,Timeliness enhances Relevance - late info is less useful
g026,g011,REINFORCES,4,https://www.fasb.org,Comparability reinforces Consistency
```

## 3. `events.csv`

```csv
date,company,event_type,description,affected_nodes,triggered_edges
2026-01-15,Generic Corp,Standard Adoption,"Adopt ASC 842: leases move on-balance-sheet, ROU Asset + Lease Liability recognized",g087;g093;g094;g065,g087-g093;g087-g094;g093-g065
2026-02-01,Generic Corp,Restatement,"Revenue restated: performance obligations split incorrectly under ASC 606, prior quarter revenue overstated",g086;g092;g100;g099,g086-g092;g099-g100
2026-02-15,Generic Corp,Audit,"Unqualified opinion issued, but material weakness in internal controls noted",g102;g097;g096,g096-g102;g097-g099
2026-03-10,Generic Corp,Inventory Change,"Switch from LIFO to FIFO disclosed, Consistency principle invoked, comparability restated",g079;g078;g011;g026,g011-g079;g011-g078
2026-04-01,Generic Corp,Quarter Close,"Q1 close: Adjusting entries for accruals/deferrals, Trial Balance balances",g076;g074;g075;g047,g076-g047;g023-g076
2026-04-15,Generic Corp,Going Concern,"Auditor issues Going Concern Warning: 12-month survival doubt, Historical Cost basis questioned",g101;g021;g035,g101-g021;g021-g035
2026-05-01,Generic Corp,Impairment,"Goodwill impaired under ASC 350, Prudence/Conservatism applied",g084;g090;g015,g090-g084;g015-g049
2026-05-20,Generic Corp,Disclosure,"Full Disclosure: contingency footnote added for lawsuit, Notes updated",g038;g069;g018,g038-g069
2026-06-30,Generic Corp,Year-End Close,"Closing entries: Revenue/Expense zeroed into Retained Earnings",g077;g071;g052;g053,g077-g071;g077-g052;g077-g053
2026-07-10,Generic Corp,IFRS Comparison,"Subsidiary reports under IFRS: LIFO inventory must be converted to FIFO for consolidation",g108;g079;g078;g006,g108-g079;g001-g079
2026-07-25,Generic Corp,Lease Event,"New lease signed: ROU Asset + Lease Liability recognized under ASC 842",g087;g093;g094,g087-g093;g087-g094
2026-08-01,Generic Corp,Revenue Event,"Multi-element contract: Performance Obligations split, revenue recognized over time under ASC 606",g086;g092;g036;g052,g036-g092;g036-g052
2026-09-01,Generic Corp,Control Failure,"Internal control failure: Material Misstatement found in Accounts Receivable",g097;g099;g057,g097-g099;g099-g100
2026-09-15,Generic Corp,Restatement,"Restatement filed: prior AR overstated, Retained Earnings corrected",g100;g057;g071,g099-g100;g070-g071
2026-10-01,Generic Corp,Standard Update,"ASU issued: FASB amends ASC, new disclosure required next quarter",g009;g005;g002,g002-g009;g009-g005
2026-11-12,Generic Corp,Audit Finding,"SOX 404: Management + Auditor attest to Internal Controls, no material weakness",g098;g097;g096,g098-g097;g096-g102
2026-12-01,Generic Corp,Inventory Write-Down,"Inventory written down to NRV, Conservatism applied, Loss recognized",g081;g058;g040;g055,g081-g058;g040-g049
2026-12-15,Generic Corp,Depreciation,"Year-end Depreciation: PPE cost allocated, Accumulated Depreciation updated",g082;g059;g064,g082-g059;g082-g064
2026-12-31,Generic Corp,Year-End Close,"Year-end close: Trial Balance balances, Balance Sheet + Income Statement + Cash Flows issued",g047;g065;g066;g067,g047-g065;g047-g066
2026-12-31,Generic Corp,Analytics Review,"Year review: Restatement drove churn in investor trust, LIFO vs FIFO changed COGS, ASC 606 restatement was largest error",g100;g079;g086;g099,g099-g100;g001-g079
```

## 4. `references.csv`

```csv
ref_id,target_id,ref_type,url,quote_or_note
r001,g001,DEFINITION,https://www.fasb.org,"GAAP = Generally Accepted Accounting Principles, US framework set by FASB"
r002,g010-g019,DEFINITION,https://www.fasb.org,"There are ten overarching principles of GAAP: Regularity, Consistency, Sincerity, Permanence, Non-Compensation, Prudence, Continuity, Periodicity, Materiality, Utmost Good Faith"
r003,g020-g023,DEFINITION,https://www.fasb.org,"Four fundamental accounting assumptions: economic entity, going concern, monetary unit, periodicity"
r004,g024-g025,DEFINITION,https://www.fasb.org,"Financial information without relevance and faithful representation is not useful"
r005,g024,DEFINITION,https://www.fasb.org,"Relevance: capable of making a difference in user decisions; predictive value, confirmatory value, materiality"
r006,g025,DEFINITION,https://www.fasb.org,"Faithful Representation: complete, neutral, free from error"
r007,g041-g042,DEFINITION,https://www.fasb.org,"Assets = Liabilities + Equity; total debits always equal total credits"
r008,g015,DISAMBIGUATION,https://www.fasb.org,"Prudence (principle g015) vs Conservatism (constraint g040) - same idea, do not create two conflicting rules"
r009,g016,DISAMBIGUATION,https://www.fasb.org,"Continuity (principle g016) restates Going Concern Assumption (g021) - same idea at different level"
r010,g017,DISAMBIGUATION,https://www.fasb.org,"Periodicity principle (g017) restates Periodicity assumption (g023) - same idea at different level"
r011,g073,CONTRAST,https://www.fasb.org,"Cash Basis violates Revenue Recognition + Matching - NOT GAAP for most entities"
r012,g079,CONTRAST,https://www.ifrs.org,"LIFO allowed under GAAP, prohibited under IFRS (IAS 2)"
r013,g086,CONTRAST,https://asc.fasb.org,"ASC 606 vs IFRS 15: same five-step model, substantially converged - do NOT treat as divergent"
r014,g087,CONTRAST,https://asc.fasb.org,"ASC 842 vs IFRS 16: GAAP keeps dual lessee model, IFRS uses single model"
r015,g008,DISAMBIGUATION,https://www.fasb.org,"Conceptual Framework guides standard-setting, does NOT override ASC - do not cite Framework as authoritative rule"
r016,g062,DISAMBIGUATION,https://www.fasb.org,"Deferred Revenue is a Liability, not Revenue - cash received does not equal revenue earned"
r017,g063,DISAMBIGUATION,https://www.fasb.org,"Prepaid Expense is an Asset, not Expense - cash paid does not equal expense incurred"
r018,g054-g055,DISAMBIGUATION,https://www.fasb.org,"Gain/Loss are peripheral, Revenue/Expense are operating - do not merge"
r019,g102-g103,DISAMBIGUATION,https://www.aicpa.org,"Unqualified = clean; Qualified = exception; Adverse = not fairly presented; Disclaimer = cannot opine"
r020,g035,CONTRAST,https://www.fasb.org,"Historical Cost vs Fair Value - two measurement bases, in tension, both exist in GAAP"
```

## Notes on this build — read before you append it

**1. The 10 principles list is a convention, not FASB codification.** The "10 principles" (Regularity through Utmost Good Faith) are widely taught, but FASB's authoritative structure is the ASC + Conceptual Framework, not a canonical list of 10. That's why `g008 Conceptual Framework` is marked `GUIDES → FASB`, not `DEFINES → GAAP`. If you want this graph to be audit-grade, add a reference row flagging that distinction — don't present the 10 as if they're in the ASC.

**2. The duplicate pairs are intentional, and they're the cross-ref test.** Prudence / Conservatism, Continuity / Going Concern, Periodicity principle / Periodicity assumption — each pair is the *same idea at a different level* (principle vs. assumption vs. constraint). The `IS_SAME_AS` / `RESTATES` edges + `DISAMBIGUATION` references are there so a future editor doesn't "fix" them by deleting one.

**3. The churn analogue is investor trust.** In the MMORPG graph, Inflation + Toxicity → Churn. Here, Material Misstatement → Restatement → loss of trust is the same shape. The Dec 31 Analytics Review event names it explicitly: "Restatement drove churn in investor trust."

**4. `triggered_edges` is the new column that pays off.** In the MMORPG file, events only listed `affected_nodes`. Here events also list `triggered_edges` (e.g. `g099-g100` for Misstatement → Restatement). That makes events *testable*: you can check whether every event's edges actually exist in `edges.csv`. If one doesn't, you found a missing edge — which is exactly what happened with the MMORPG desync incident implying a missing CI/CD → Desync edge.

Want me to do the same full build for the **next** expansion the MMORPG file teed up — the Combat Counters subgraph + Economy Feedback Loop as `edges_v2.csv` — so you have both graphs in the same repo, same format?
