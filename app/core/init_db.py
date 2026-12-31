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

        CREATE TABLE IF NOT EXISTS test_cases (
            test_case_id TEXT PRIMARY KEY,
            requirement_id TEXT NOT NULL,
            scenario_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            preconditions TEXT NOT NULL DEFAULT '[]',
            test_data TEXT NOT NULL DEFAULT '{}',
            steps TEXT NOT NULL DEFAULT '[]',
            expected_result TEXT NOT NULL,
            priority TEXT NOT NULL
                CHECK (priority IN ('low', 'medium', 'high')),
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'approved', 'rejected')),
            execution_status TEXT NOT NULL DEFAULT 'not_run'
                CHECK (execution_status IN ('not_run', 'passed', 'failed', 'blocked')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
    """

    with get_connection(database_path) as conn:
        conn.executescript(query)