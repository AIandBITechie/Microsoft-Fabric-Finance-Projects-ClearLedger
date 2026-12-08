-- Run in a dedicated Fabric Warehouse. Replace clearledger_lh with YOUR Lakehouse SQL database name.

-- First-time setup. Tables are intentionally not dropped automatically.

CREATE TABLE dbo.[dataquality] (
  [Rule] varchar(200) NULL,
  [Rows] bigint NULL
);

CREATE TABLE dbo.[dimchannel] (
  [ChannelKey] bigint NULL,
  [Channel] varchar(200) NULL,
  [FeeBps] bigint NULL,
  [FixedFeeCents] bigint NULL
);

CREATE TABLE dbo.[dimdate] (
  [DateKey] bigint NULL,
  [Date] date NULL,
  [Month] varchar(200) NULL,
  [Weekday] varchar(200) NULL
);

CREATE TABLE dbo.[dimmerchant] (
  [MerchantKey] bigint NULL,
  [Merchant] varchar(200) NULL,
  [Sector] varchar(200) NULL,
  [Region] varchar(200) NULL
);

CREATE TABLE dbo.[factpayment] (
  [PaymentID] varchar(200) NULL,
  [DateKey] bigint NULL,
  [MerchantKey] bigint NULL,
  [ChannelKey] bigint NULL,
  [Status] varchar(200) NULL,
  [Captured] bigint NULL,
  [AttemptCents] bigint NULL,
  [ProcessedCents] bigint NULL,
  [FeeCents] bigint NULL,
  [ExpectedNetCents] bigint NULL,
  [Settled] bigint NULL,
  [ExpectedSettledCents] bigint NULL,
  [BankCreditCents] bigint NULL,
  [VarianceCents] bigint NULL,
  [OutstandingCents] bigint NULL,
  [OverdueCents] bigint NULL,
  [DueDate] date NULL,
  [SettlementDate] date NULL,
  [LateSettlement] bigint NULL,
  [Exception] bigint NULL,
  [ReviewReason] varchar(200) NULL
);

CREATE TABLE dbo.[forecast] (
  [Date] date NULL,
  [ActualCents] bigint NULL,
  [PredictedCents] bigint NULL,
  [Phase] varchar(200) NULL
);

CREATE TABLE dbo.[journal] (
  [JournalID] varchar(200) NULL,
  [PaymentID] varchar(200) NULL,
  [JournalDate] date NULL,
  [Account] varchar(200) NULL,
  [DebitCents] bigint NULL,
  [CreditCents] bigint NULL
);

CREATE TABLE dbo.[quarantine] (
  [SourceRow] bigint NULL,
  [PaymentID] varchar(200) NULL,
  [Reason] varchar(200) NULL
);
