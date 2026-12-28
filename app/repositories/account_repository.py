accounts={
    "Acccount Number": "Balance",
    "ACC1001":25000,
    "ACC1002":50000,
    "ACC1003":75000,
    "ACC1004": 0,

}

def get_account(account_number:str)->int|None:
    """
    Get the account details 
    Args: account_number (str): The account number to retrieve details for.
    Returns: int|None: The account balance if found, otherwise None.
    """
    return accounts.get(account_number)