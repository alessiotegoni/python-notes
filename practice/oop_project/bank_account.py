class BalanceException(Exception):
    pass

class BankAccount:
    def __init__(self, initial_amount, acct_name):
        self.balance = initial_amount
        self.name = acct_name
        print(f"\n Account '{self.name}' created. \n Balance = ${self.balance: .2f}")

    def get_balance(self):
        print(f"\nAccount '{self.name}' balance = ${self.balance: .2f}")

    def deposit(self, amount: float):
        self.balance += amount
        print("\n Deposit complete")
        self.get_balance()

    def withdraw(self, amount):
        try:
            self.viable_transaction(amount)
            self.balance -= amount
            print("\n Withdraw complete.")
            self.get_balance()
        except BalanceException as exc:
            print(f"Withdraw interrupted: {exc}")

    def transfer(self, amount, account):
        try:
            print("\n**************\n\nBeginning Transfer..🚀")
            self.viable_transaction(amount)
            self.withdraw(amount)
            account.deposit(amount)
            print("\nEnded Transfer..✅\n\n **************")
        except BalanceException as exc:
            print(f"Trasnfer interrupted: {exc}")

    def viable_transaction(self, amount):
        if amount > self.balance:
            raise BalanceException(f"\n Sorry, account '{self.name}' only has a balance of {self.balance: .2f}")

class InterestRewardsAcct(BankAccount):
    def deposit(self, amount):
        # self.balance += (amount * 1.05)
        return super().deposit(amount * 1.05)

class SavingsAcct(InterestRewardsAcct):
    def __init__(self, initial_amount, acct_name):
        super().__init__(initial_amount, acct_name)
        self.fee = 5

    def withdraw(self, amount):
        return super().withdraw(amount + self.fee)
