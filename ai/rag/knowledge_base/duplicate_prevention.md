# Duplicate Transaction Prevention Rules

Category: Banking
Module: Transaction Management
Source: BankTest AI Business Rules
Rule IDs: BR-009, BR-010

## BR-009: Idempotent Transfer Requests

A client must provide an idempotency key for a transfer request.

Expected behavior:
- A new idempotency key allows a new transaction.
- Repeating the same key with identical transaction details
  must not execute the transfer again.
- The repeated request should return the original transaction result.
- Account balances must not be debited twice.

## BR-010: Idempotency Key Conflict

An idempotency key must not be reused with different transaction details.

Expected behavior:
- Reusing a key with a different sender, receiver or amount
  must return a conflict.
- The conflicting request must not execute another transfer.
- Existing transaction records must remain unchanged.