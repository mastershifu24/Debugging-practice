import csv
import threading

class BankAccount:
    def __init__(self, account_id, balance=0):
        self.account_id = account_id
        self.balance = balance
        self.lock = threading.Lock()      # BUG #1: Lock created but never acquired
    
    def deposit(self, amount):
        self.balance += amount            # BUG #1: Modifying balance without lock
        print(f"Deposited {amount}. New balance: {self.balance}")
    
    def withdraw(self, amount):
        if self.balance >= amount:        # BUG #1: Reading balance without lock
            self.balance -= amount        # BUG #1: Writing without lock
            print(f"Withdrew {amount}. New balance: {self.balance}")
        else:
            print("Insufficient funds")
    
    def get_balance(self):
        return self.balance               # BUG #1: Reading without lock


class Bank:
    def __init__(self, accounts_file=None):
        self.accounts = {}
        if accounts_file:
            self.load_accounts(accounts_file)
    
    def load_accounts(self, file_path):
        # BUG #2: File opened but never closed (resource leak)
        # BUG #3: Header row not skipped (crashes on 'balance' string)
        data = csv.reader(open(file_path, 'r'))
        for row in data:
            # BUG #3: row[0] is 'account_id' header, row[1] is 'balance' header
            # BUG #4: Hardcoded indices row[0], row[1] instead of column names
            self.accounts[row[0]] = BankAccount(row[0], float(row[1]))
    
    def get_account(self, account_id, default_account=[]):  # BUG #5: Mutable default argument
        if account_id in self.accounts:
            return self.accounts[account_id]
        else:
            return default_account        # BUG #6: Returns empty list [] instead of None
    
    def transfer(self, from_id, to_id, amount):
        from_account = self.get_account(from_id)
        to_account = self.get_account(to_id)
        
        # BUG #6: 'if not []' works but is fragile (relies on empty list being falsy)
        if not from_account or not to_account:
            print("Account not found")
            return False
        
        # BUG #7: Wrong order — withdraw before deposit
        # BUG #8: No rollback — if deposit fails after withdraw, money disappears
        from_account.withdraw(amount)
        to_account.deposit(amount)
        return True


def main():
    # BUG #9: No error handling — crashes if file missing or CSV has bad data
    bank = Bank("accounts.csv")
    
    bank.transfer("123", "456", 100)
    
    for acc_id in bank.accounts:
        print(f"{acc_id}: {bank.accounts[acc_id].get_balance()}")

if __name__ == "__main__":
    main()