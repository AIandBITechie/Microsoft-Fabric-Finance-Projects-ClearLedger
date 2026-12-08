-- Full-batch identity: all residuals should be 0. Integer cents prevent floating-point drift.
SELECT SUM(ProcessedCents-FeeCents-OutstandingCents+VarianceCents-BankCreditCents) AS CashBridgeResidualCents,
       SUM(ExpectedNetCents-ExpectedSettledCents-OutstandingCents) AS NetReceiptResidualCents,
       SUM(BankCreditCents-ExpectedSettledCents-VarianceCents) AS BankResidualCents
FROM dbo.factpayment;
-- Per-payment journal control: zero rows expected.
SELECT JournalID, SUM(DebitCents-CreditCents) AS ImbalanceCents
FROM dbo.journal GROUP BY JournalID HAVING SUM(DebitCents-CreditCents) <> 0;
-- Stable grain: zero rows expected.
SELECT PaymentID, COUNT(*) AS RowsPerPayment FROM dbo.factpayment GROUP BY PaymentID HAVING COUNT(*)<>1;
-- Review only; a bank difference is not evidence of fraud.
SELECT TOP 100 PaymentID, DueDate, SettlementDate, OutstandingCents, VarianceCents, ReviewReason
FROM dbo.factpayment WHERE Exception=1 OR OverdueCents>0 ORDER BY OverdueCents DESC, VarianceCents;
