-- Run after all notebooks and SQL endpoint synchronization have completed.
-- Full sample snapshot refresh, inside one transaction. Never use this against production tables.
BEGIN TRANSACTION;
DELETE FROM dbo.[dataquality];
INSERT INTO dbo.[dataquality] ([Rule], [Rows]) SELECT [Rule], [Rows] FROM [clearledger_lh].[dbo].[dataquality];
DELETE FROM dbo.[dimchannel];
INSERT INTO dbo.[dimchannel] ([ChannelKey], [Channel], [FeeBps], [FixedFeeCents]) SELECT [ChannelKey], [Channel], [FeeBps], [FixedFeeCents] FROM [clearledger_lh].[dbo].[dimchannel];
DELETE FROM dbo.[dimdate];
INSERT INTO dbo.[dimdate] ([DateKey], [Date], [Month], [Weekday]) SELECT [DateKey], [Date], [Month], [Weekday] FROM [clearledger_lh].[dbo].[dimdate];
DELETE FROM dbo.[dimmerchant];
INSERT INTO dbo.[dimmerchant] ([MerchantKey], [Merchant], [Sector], [Region]) SELECT [MerchantKey], [Merchant], [Sector], [Region] FROM [clearledger_lh].[dbo].[dimmerchant];
DELETE FROM dbo.[factpayment];
INSERT INTO dbo.[factpayment] ([PaymentID], [DateKey], [MerchantKey], [ChannelKey], [Status], [Captured], [AttemptCents], [ProcessedCents], [FeeCents], [ExpectedNetCents], [Settled], [ExpectedSettledCents], [BankCreditCents], [VarianceCents], [OutstandingCents], [OverdueCents], [DueDate], [SettlementDate], [LateSettlement], [Exception], [ReviewReason]) SELECT [PaymentID], [DateKey], [MerchantKey], [ChannelKey], [Status], [Captured], [AttemptCents], [ProcessedCents], [FeeCents], [ExpectedNetCents], [Settled], [ExpectedSettledCents], [BankCreditCents], [VarianceCents], [OutstandingCents], [OverdueCents], [DueDate], [SettlementDate], [LateSettlement], [Exception], [ReviewReason] FROM [clearledger_lh].[dbo].[factpayment];
DELETE FROM dbo.[forecast];
INSERT INTO dbo.[forecast] ([Date], [ActualCents], [PredictedCents], [Phase]) SELECT [Date], [ActualCents], [PredictedCents], [Phase] FROM [clearledger_lh].[dbo].[forecast];
DELETE FROM dbo.[journal];
INSERT INTO dbo.[journal] ([JournalID], [PaymentID], [JournalDate], [Account], [DebitCents], [CreditCents]) SELECT [JournalID], [PaymentID], [JournalDate], [Account], [DebitCents], [CreditCents] FROM [clearledger_lh].[dbo].[journal];
DELETE FROM dbo.[quarantine];
INSERT INTO dbo.[quarantine] ([SourceRow], [PaymentID], [Reason]) SELECT [SourceRow], [PaymentID], [Reason] FROM [clearledger_lh].[dbo].[quarantine];
COMMIT TRANSACTION;
