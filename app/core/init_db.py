from app.core.database import get_connection


def create_tables(database_path=None):
    query = """
        CREATE TABLE IF NOT EXISTS accounts (
            account_id TEXT PRIMARY KEY,
            balance INTEGER NOT NULL DEFAULT 0 CHECK (balance >= 0)
        );

        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            idempotency_key TEXT NOT NULL UNIQUE,
            from_account TEXT NOT NULL,
            to_account TEXT NOT NULL,
            amount INTEGER NOT NULL CHECK (amount > 0),
            status TEXT NOT NULL,
            message TEXT,
            FOREIGN KEY (from_account) REFERENCES accounts(account_id),
            FOREIGN KEY (to_account) REFERENCES accounts(account_id)
        );
    """

    with get_connection(database_path) as conn:
        conn.executescript(query)