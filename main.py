import random
import string
import hashlib
from Database import connect_to_database


def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()



def verify_pin(input_pin,stored_hash):
    return input_pin == stored_hash


#DB AND TABLE INITALIZE
def initialize_tables():
    connection=connect_to_database()
    if not connection:
        return False
    

    try:
        cursor=connection.cursor()

        create_account_table="""
        CREATE TABLE IF NOT EXISTS accounts(
            account_number VARCHAR(50) PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            pin VARCHAR(64) NOT NULL,
            balance DECIMAL(15,2) DEFAULT 0.00,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
"""

        create_audit_table="""
        CREATE TABLE IF NOT EXISTS audit(
            id SERIAL PRIMARY KEY,
            account_number VARCHAR(50),
            holder_name VARCHAR(100) NOT NULL,
            action VARCHAR(100) NOT NULL,
            amount DECIMAL(15,2) DEFAULT 0.00,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_number) REFERENCES accounts(account_number)
            ON DELETE CASCADE
        );
"""     
        cursor.execute(create_account_table)
        cursor.execute(create_audit_table)

        connection.commit()
        cursor.close()
        return True

    except Exception as error:
        print(f"Error initalizing table:{error}")
        return False
    

class Account:
    def __init__(self, name="", pin="", account_number=""):
        self.__account_number=(
            account_number if account_number else self.__generate_account_number()
        )
        self.__name=name
        self.__pin=pin
        self.__balance=0.0
    
    @staticmethod
    def __generate_account_number():
        return "".join(random.choices(string.ascii_uppercase + string.digits, k=10))

    def get_account_number(self):
        return self.__account_number
    
    def get_pin(self):
        return self.__pin
    
    def get_pin(self):
        return self.__pin
    
    def get_name(self):
        return self.__name
    
    def get_balance(self):
        return self.__balance
    

    def set_pin(self,pin):
        self.__pin = pin
    
    def set_name(self,name):
        self.__name = name
    
    def set_balance(self,balance):
        self.__balance=balance


    def deposit(self, amount):
        if amount<=0:
            return False
        self.__balance+=amount
        return True
    
    def withdraw(self,amount):
        if amount<=0 or amount>self.__balance:
            return False
        self.__balance-=amount
        return True


    #DATABASE CRUD
    @classmethod
    def load_from_db(cls,account_number,pin):
        connection=connect_to_database()
        if not connection:
            return False
        

        try:
            cursor=connection.cursor()
            cursor.execute(
                "SELECT account_number, name, pin, balance FROM accounts WHERE account_number=%s",
                (account_number,),
            )
            result=cursor.fetchone()
            connection.commit()
            cursor.close()
            if result:
                stored_pin_hash=result[2]
                if verify_pin(pin,stored_pin_hash):
                    account=cls(result[1],result[2],result[0])
                    account.set_balance(float(result[3]))
                    return account
        except Exception as error:
            print(f"Error loading account, {error}")
            return None
        

    def save_to_db(self):
        connection=connect_to_database()
        if not connection:
            return False
        

        try:
            cursor=connection.cursor()
            cursor.execute(
            """INSERT INTO accounts(account_number,name,pin,balance)
            VALUES(%s,%s,%s,%s)
            ON CONFLICT (account_number)
            DO UPDATE SET
                name=%s,
                pin=%s,
                balance=%s
            """,
            (
                self.__account_number,
                self.__name,
                self.__pin,
                self.__balance,
                self.__name,
                self.__pin,
                self.__balance
            )
        )
            connection.commit()
            cursor.close()
            return True
        except Exception as error:
            print(f"Error SAVING account, {error}")
            return None

    def delete_from_db(self):
        connection=connect_to_database()
        if not connection:
            return False
        

        try:
            cursor=connection.cursor()
            cursor.execute(
                """DELETE FROM audit WHERE account_number=%s
                """,(self.__account_number,),
                )
            cursor.execute(
                """DELETE FROM accounts WHERE account_number=%s
                """,
                (self.__account_number,),
            )
            connection.commit()
            cursor.close()
            return True
        except Exception as error:
            print(f"Error CLOSING account, {error}")
            return None

#AUDIT CLASS
class Audit:
    @staticmethod
    def log_action(account_number,holder_name,action,amount=0.0):
        connection=connect_to_database()
        if not connection:
            return False
        

        try:
            cursor=connection.cursor()
            cursor.execute(
                """INSERT INTO audit(account_number,holder_name,action,amount) VALUES(%s,%s,%s,%s)
                """,
                (account_number,
                 holder_name,
                 action,
                 amount,),
            )
            connection.commit()
            cursor.close()
            return True
        except Exception as error:
            print(f"Error LOGGING audit account, {error}")
            return None
    @staticmethod
    def get_single_audit_log(account_number):
        connection=connect_to_database()
        if not connection:
            return []
        

        try:
            cursor=connection.cursor()
            cursor.execute(
                """
                SELECT id,holder_name,action,amount,timestamp FROM audit 
                WHERE account_number=%s
                ORDER BY timestamp DESC
                """,
                (account_number,),
            )
            results=cursor.fetchall()
            connection.commit()
            cursor.close()
            logs=[]
            for row in results:
                logs.append(
                    {
                        "id":row[0],
                        "holder_name":row[1],
                        "action":row[2],
                        "amount":row[3],
                        "timestamp":row[4],
                    }
                )
            return logs
        except Exception as error:
            print(f"Error GET LOGGING audit account, {error}")
            return None
        
    @staticmethod
    def get_all_audit_logs():
        connection = connect_to_database()
        if not connection:
            return []
            
        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT id, account_number, holder_name, action, amount, timestamp 
                FROM audit 
                ORDER BY timestamp DESC
                """
            )
            results = cursor.fetchall()
            cursor.close()
            
            logs = []
            for row in results:
                logs.append({
                    'id': row[0],
                    'account_number': row[1],
                    'holder_name': row[2],
                    'action': row[3],
                    'amount': float(row[4]),
                    'timestamp': row[5]
                })
            return logs
        except Exception as error:
            print(f"Error retrieving all audit logs: {error}")
            return []
    
    @staticmethod
    def clear_audit_logs():
        connection = connect_to_database()
        if not connection:
            return False
            
        try:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM audit")
            connection.commit()
            cursor.close()
            return True
        except Exception as error:
            print(f"Error clearing audit logs: {error}")
            return False

#BANK SYSTEM
class BankSystem:
    def __init__(self):
        initialize_tables()
    
    def create_account(self, name, pin):
        account = Account(name, pin)
        if account.save_to_db():
            Audit.log_action(account.get_account_number(), account.get_name(), "Account Created", 0.0)
            return account
        return None
    
    def read_account(self, account_number, pin):
        account = Account.load_from_db(account_number, pin)
        if account:
            Audit.log_action(account_number, account.get_name(), "Balance checked", 0.0)
        return account
    
    def update_account(self, account):
        return account.save_to_db()
    
    def delete_account(self, account_number, pin):
        account = Account.load_from_db(account_number, pin)
        if account:
            success = account.delete_from_db()
            if success:
                Audit.log_action(account_number, account.get_name(), "Account Deleted", 0.0)
                return True
        return False


    def deposit(self, account_number, pin, amount):
        account = Account.load_from_db(account_number, pin)
        if account and account.deposit(amount):
            if account.save_to_db():
                Audit.log_action(account_number, account.get_name(), "Amount deposited", amount)
                return True
        return False
    
    def withdraw(self, account_number, pin, amount):
        account = Account.load_from_db(account_number, pin)
        if account and account.withdraw(amount):
            if account.save_to_db():
                Audit.log_action(account_number, account.get_name(), "Amount withdrawn", amount)
                return True
        return False
    
    def get_account_balance(self, account_number, pin):
        account = self.read_account(account_number, pin)
        return account.get_balance() if account else None
    
    def get_audit_logs(self, account_number):
        return Audit.get_single_audit_log(account_number)
    
    def get_all_audit_logs(self):
        return Audit.get_all_audit_logs()
    
    def clear_audit_logs(self):
        return Audit.clear_audit_logs()
    
#VALID AMOUNT INPUT
def get_valid_amount(prompt):
    while True:
        try:
            amount=float(input(prompt))
            if amount <= 0:
                print("Amount must be greater than zero")
                continue
            return amount
        except ValueError:
            print("Please enter a valid amount in numbers")


#Functions
def check_balance_cli(bank, account):
    
    print("=" * 40)
    print("         ACCOUNT BALANCE")
    print("=" * 40)
    
    balance = bank.get_account_balance(account.get_account_number(), account.get_pin())
    if balance is not None:
        print(f"Current Balance: ${balance:.2f}")
    else:
        print("Balance nikalne mein error aaya.")
    
    input("Press Enter to continue...")

def deposit_money_cli(bank, account):
    
    print("=" * 40)
    print("deposit money")
    print("=" * 40)
    
    amount = get_valid_amount("Enter the Amount You Need to Deposit  : $")
    
    if bank.deposit(account.get_account_number(), account.get_pin(), amount):
        print(f"${amount:.2f} successfully Deposit!")
        # Display ke liye account balance update karo
        account = bank.read_account(account.get_account_number(), account.get_pin())
        if account:
            print(f"Total Balance: ${account.get_balance():.2f}")
    else:
        print("Their is a Problem While Deposit the Money, Please Try Again ")
    
    input("Press Enter to continue...")

def withdraw_money_cli(bank, account):
    print("=" * 40)
    print("withdraw money")
    print("=" * 40)
    
    amount = get_valid_amount("Enter the Money You Need To WithDraw : $")
    
    if bank.withdraw(account.get_account_number(), account.get_pin(), amount):
        print(f"${amount:.2f} Withdraw successfully!")
        # Display ke liye account balance update karo
        account = bank.read_account(account.get_account_number(), account.get_pin())
        if account:
            print(f"Total Balance: ${account.get_balance():.2f}")
    else:
        print("Their is a Problem While Withdrawing the Money, Please Try Again.")
    
    input("Press Enter to continue...")

def view_transaction_history_cli(bank, account):
    print("=" * 40)
    print("TRANSACTION HISTORY")
    print("=" * 40)
    
    logs = bank.get_audit_logs(account.get_account_number())
    if not logs:
        print("No Transaction History Found")
    else:
        print(f"{'ID':<5} {'Name':<15} {'Action':<20} {'Amount':<10} {'Time':<20}")
        print("-" * 70)
        for log in logs:
            amount_str = f"${log['amount']:.2f}" if log['amount'] > 0 else ""
            print(f"{log['id']:<5} {log['holder_name']:<15} {log['action']:<20} {amount_str:<10} {log['timestamp']:<20}")
    
    input("Press Enter to continue...")

def update_account_info_cli(bank, account):
    print("=" * 40)
    print("ACCOUNT INFO UPDATE KARO")
    print("=" * 40)
    print("1. Naam badlo")
    print("2. PIN badlo")
    print("3. Account Menu par wapas jao")
    print("=" * 40)
    
    choice = input("Enter Your Choice (1-3): ").strip()
    
    if choice == '1':
        new_name = input("Enter New Name: ").strip()
        if new_name:
            account.set_name(new_name)
            if bank.update_account(account):
                print("Name successfully updated !")
            else:
                print("Their is a Problem While Updating your Name, Please Try Again.")
        else:
            print("Name can not be empty.")
    elif choice == '2':
        old_pin = input("Enter Current PIN: ").strip()
        if verify_pin(old_pin, account.get_pin()):
            new_pin = input("New 4-digit PIN: ").strip()
            if len(new_pin) == 4 and new_pin.isdigit():
                confirm_pin = input("New PIN confirm : ").strip()
                if new_pin == confirm_pin:
                    account.set_pin(new_pin)
                    if bank.update_account(account):
                        print("PIN successfully updated!")
                    else:
                        print("Their is a Problem While Updating your pin, Please Try Again.")
                else:
                    print("PINs doesnot match.")
            else:
                print("PIN should be 4-digit number")
        else:
            print("Wrong current PIN.")
    elif choice != '3':
        print("Enter the Valid choice.")
    
    input("Press Enter to continue...")

def delete_account_cli(bank, account):
    print("=" * 40)
    print(" ACCOUNT DELETE")
    print("=" * 40)
    print("WARNING: THIS ACTION CANNOT BE REPEATED!")
    print(" For Confirmation you need to give:")
    print(f"1. Account Number: {account.get_account_number()}")
    print("2. PIN")
    print("=" * 40)
    
    confirmation = input("Do You Really Want To Delete your Account (yes/no): ").strip().lower()
    if confirmation != 'yes':
        print("Account deletion canceled")
        input("Press Enter to continue...")
        return False
    
    # Security ke liye account number aur PIN verify karo
    acc_num_input = input("Re-Enter Your Account NUmber: ").strip()
    pin_input = input("Re_enter Your Pin: ").strip()
    
    if acc_num_input == account.get_account_number() and verify_pin(pin_input, account.get_pin()):
        if bank.delete_account(account.get_account_number(), pin_input):
            print("Account successfully deleted!")
            input("Press Enter to continue...")
            return True
        else:
            print("Their is a Problem while deleting your account, please try again.")
    else:
        print("Account number or PIN  is wrong. Deletion canceled .")
    
    input("Press Enter to continue...")
    return False


#CLI MENU FUNCTION
def create_account_cli(bank):
    print("="*40)
    print("Create New Account")
    print("="*40)
    name=input("Enter Your Name: ").strip()
    if not name:
        print("Name can not be empty/ignored.")
        input("Press Enter to Continue...")
        return
    
    pin=input("Enter Your 4 digit pin: ").strip()
    if len(pin)!=4 or not pin.isdigit():
        print("Pin must be 4-digit number.")
        input("Press Enter to Continue...")
        return
    
    confirm_pin=input("Confirm Your 4 digit pin: ").strip()
    if pin!=confirm_pin:
        print("Pin is not matching.")
        input("Press Enter to Continue...")
        return
    account=bank.create_account(name,pin)
    if account:
        print(f"\n Account Successfully Created")
        print(f"\n Account NUmber:{account.get_account_number()}")
        print(f"\n Save Your ACCOUNT NUMBER and PIN securely")

    else:
        print("Account can not be created try again")
    
    input("Press enter to continue...")
    
def login_account_cli(bank):
    print("=" * 40)
    print("ACCOUNT LOGIN")
    print("=" * 40)
    
    account_number = input("Enter Account Number: ").strip()
    if not account_number:
        print("Account number can not be Empty.")
        input("Press Enter to continue...")
        return
    
    pin = input("Enter Your Pin: ").strip()
    
    account = bank.read_account(account_number, pin)
    if not account:
        print("Wrong account number or PIN.")
        input("Press Enter to continue...")
        return
    while True:
        print("=" * 40)
        print(f" WELCOME, {account.get_name()}!")
        print(f"ACCOUNT: {account.get_account_number()}")
        print("=" * 40)
        print("1. Check Balance ")
        print("2. Deposit Money")
        print("3. Withdraw The Money")
        print("4. Chech Transaction History ")
        print("5. Update theAccount Info ")
        print("6. Delete your Account ")
        print("7. Logout")
        print("=" * 40)
        
        choice = input("Enter your Choice (1-7): ").strip()
        
        if choice == '1':
            check_balance_cli(bank, account)
        elif choice == '2':
            deposit_money_cli(bank, account)
        elif choice == '3':
            withdraw_money_cli(bank, account)
        elif choice == '4':
            view_transaction_history_cli(bank, account)
        elif choice == '5':
            update_account_info_cli(bank, account)
        elif choice == '6':
            if delete_account_cli(bank, account):
                break  # Deletion ke baad main menu par wapas jaao
        elif choice == '7':
            break  # Logout
        else:
            print("Galat choice. Kripya fir se try karein.")
            input("Press Enter to continue...")


#MAIN MENU OF CLI
def main_menu_cli():
    bank=BankSystem()
    while True:
        print("="*40)
        print("BANK MANAGEMENT SYSTEM")
        print("1. New Account")
        print("2. Login Account")
        #print("="*10,"ADMINS ONLY","="*10)
        #print("3. View All Audit Logs")
        #print("4. View Single Audit Log")
        #print("5. Clear All Audit Logs")
        #print("6. Clear Single Audit Logs")
        print("0.  Exit")
        print("="*40)

        choice=input("Enter your Choice (0-2): ").strip()

        if choice=="1":
            create_account_cli(bank)

        elif choice=="2":
            login_account_cli(bank)

        elif choice=="0":
            print("Thank you for your visit ")
            break
        else:
            print("Invalid Choice, try again")
            print("Press Enter to Continue")


if __name__=="__main__":
    main_menu_cli()