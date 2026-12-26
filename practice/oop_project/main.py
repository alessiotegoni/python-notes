from bank_account import *

Dave = BankAccount(1000, "Dave")
Sara = BankAccount(2000, "Sara")

Jim = InterestRewardsAcct(1000, "Jim")
Jim.deposit(100)

# Dave.get_balance()
# Dave.deposit(50)
Dave.withdraw(3000)

Dave.transfer(20, Sara)
