# Account Validation Business Rules

Category: Banking
Module: Account Management
Source: BankTest AI Business Rules
Rule IDs: BR-004, BR-005

## BR-004: Account Existence

An account must exist before it can participate
in a banking transaction.

Expected behavior:
- Existing accounts should be accepted.
- Non-existing sender accounts must be rejected.
- Non-existing receiver accounts must be rejected.
- Rejected transactions must not modify account balances.

## BR-005: Account Creation

A new account must have a unique account ID.

Expected behavior:
- A new unique account ID can be created.
- An existing account ID must not create a duplicate account.
- Initial balance must not be negative.
- Successful account creation should persist the account.