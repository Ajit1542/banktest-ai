# Account Balance Management Rules

Category: Banking
Module: Account Management
Source: BankTest AI Business Rules
Rule IDs: BR-006, BR-007

## BR-006: Balance Update After Transfer

A successful transfer must update both account balances.

Expected behavior:
- Sender balance decreases by the transfer amount.
- Receiver balance increases by the transfer amount.
- Both updates must be part of one atomic transaction.
- If the transfer fails, neither balance should be modified.

## BR-007: Balance Enquiry

Customers should be able to retrieve their account balance.

Expected behavior:
- Existing accounts return their current balance.
- Unknown accounts return an account-not-found error.
- Balance enquiry must not modify account data.