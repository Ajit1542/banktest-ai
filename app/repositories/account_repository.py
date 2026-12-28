accounts={
    "ACC1001":25000,
    "ACC1002":50000,
    "ACC1003":75000,
    "ACC1004": 0,

}

def get_account(account_id:str)->int|None:
    """
    Get the account details 
    Args: account_number (str): The account number to retrieve details for.
    Returns: int|None: The account balance if found, otherwise None.
    """
    return accounts.get(account_id)

def update_account_balance(account_id: str, new_balance: int)->bool:
    """
    Update the account_balance.
    Args: account_id (str): The account number to update balance.
          new_balance (int): The amount to be added/deducted in/from account
    Returns : True:  if updated.
              False: if the account doesn't exist
    """
    if account_id in accounts:
        accounts[account_id] = new_balance
        return True
    return False 

