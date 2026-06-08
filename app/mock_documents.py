MOCK_DOCUMENTS: dict[str, str] = {
    "salary_slip_sample": """
SALARY SLIP
Month: April 2024
--------------------------------------------------
Employee Name   : Rahul Sharma
Employee ID     : EMP-20145
Designation     : Senior Software Engineer
Department      : Engineering
Employer        : TechCorp India Pvt. Ltd.
PAN             : ABCPS1234K
--------------------------------------------------
EARNINGS
Basic Salary        : 45,000.00
House Rent Allowance: 18,000.00
Transport Allowance :  2,500.00
Special Allowance   :  9,500.00
Gross Earnings      : 75,000.00
--------------------------------------------------
DEDUCTIONS
Provident Fund      :  5,400.00
Professional Tax    :    200.00
Income Tax (TDS)    :  6,800.00
Total Deductions    : 12,400.00
--------------------------------------------------
NET TAKE-HOME PAY   : 62,600.00
--------------------------------------------------
Bank Account        : HDFC XXXX-XXXX-4521
""",

    "bank_statement_sample": """
BANK STATEMENT
Bank: HDFC Bank
Account Holder : Rahul Sharma
Account Number : XXXX-XXXX-4521
Account Type   : Savings
Statement Period: 01 January 2024 to 31 March 2024
--------------------------------------------------
Opening Balance     :  1,82,000.00
Total Credits (12)  :  2,25,600.00
Total Debits  (35)  :  1,93,100.00
Closing Balance     :  2,14,500.00
Average Monthly Balance: 1,95,000.00
--------------------------------------------------
REGULAR DEBITS (EMI)
Car Loan EMI        :  8,500.00  (monthly, 15th)
Personal Loan EMI   :  4,200.00  (monthly, 10th)
Total Existing EMI  : 12,700.00
--------------------------------------------------
BOUNCED / RETURNED TRANSACTIONS: 0
--------------------------------------------------
""",

    "bank_statement_risky": """
BANK STATEMENT
Bank: Axis Bank
Account Holder : Priya Mehta
Account Number : XXXX-XXXX-7890
Account Type   : Savings
Statement Period: 01 January 2024 to 31 March 2024
--------------------------------------------------
Opening Balance     :    42,000.00
Total Credits (8)   :    98,500.00
Total Debits  (41)  :    97,200.00
Closing Balance     :    43,300.00
Average Monthly Balance: 41,500.00
--------------------------------------------------
REGULAR DEBITS (EMI)
Home Loan EMI       : 18,000.00  (monthly, 5th)
Two-Wheeler EMI     :  3,800.00  (monthly, 8th)
Total Existing EMI  : 21,800.00
--------------------------------------------------
BOUNCED / RETURNED TRANSACTIONS: 4
  - 2024-01-10  ECS Return - Insufficient Funds  -3,800.00
  - 2024-01-22  Cheque Return                    -2,000.00
  - 2024-02-10  ECS Return - Insufficient Funds  -3,800.00
  - 2024-03-09  ECS Return - Insufficient Funds  -3,800.00
--------------------------------------------------
""",

    "business_income_sample": """
PROFIT & LOSS STATEMENT
Business Name  : Sharma Enterprises
Proprietor     : Rahul Sharma
GSTIN          : 07AAAPS1234K1Z5
Period         : April 2023 to March 2024 (FY 2023-24)
--------------------------------------------------
INCOME
Gross Revenue from Operations : 18,60,000.00
Other Income                  :     45,000.00
Total Income                  : 19,05,000.00
--------------------------------------------------
EXPENSES
Cost of Goods Sold            :  8,20,000.00
Salaries & Wages              :  1,80,000.00
Rent & Utilities              :    60,000.00
Marketing & Admin             :    40,000.00
Depreciation                  :    85,000.00
Other Operating Expenses      :    80,000.00
Total Expenses                : 12,65,000.00
--------------------------------------------------
Net Profit Before Tax         :  6,40,000.00
Income Tax                    :  1,28,000.00
Net Profit After Tax          :  5,12,000.00
Average Monthly Net Income    :    42,667.00
--------------------------------------------------
""",

    "salary_slip_low_income": """
SALARY SLIP
Month: April 2024
--------------------------------------------------
Employee Name   : Anita Verma
Employee ID     : EMP-40321
Designation     : Junior Associate
Employer        : Sunrise Retail Ltd.
--------------------------------------------------
EARNINGS
Basic Salary        : 14,000.00
HRA                 :  5,600.00
Conveyance          :    800.00
Gross Earnings      : 20,400.00
--------------------------------------------------
DEDUCTIONS
Provident Fund      :  1,680.00
Professional Tax    :    150.00
Total Deductions    :  1,830.00
--------------------------------------------------
NET TAKE-HOME PAY   : 18,570.00
--------------------------------------------------
Bank Account        : SBI XXXX-XXXX-3312
""",
}
