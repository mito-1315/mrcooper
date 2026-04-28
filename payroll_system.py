import random
from datetime import date


class User:
    def __init__(self, name, id, role, gross, is_insured, tdspercent, joindate, bonus, is_bonus=False, is_active=True, leavedays=None,resigndate=None):
        self.name = name
        self.id = id
        self.role = role
        self.gross = gross
        self.basic = gross * 0.5
        self.hra = self.basic * 0.4
        self.allowance = gross - self.basic - self.hra
        self.pf = self.basic * 0.12
        self.is_insured = is_insured
        self.esic = self.basic * 0.0075 if is_insured else 0
        self.tds = gross * (tdspercent / 100)
        self.bank_account_number = None
        self.bank_account_name = None
        self.payslips = []
        self.is_active = True if resigndate is None else False
        self.leavedays = leavedays
        self.joindate = joindate
        self.resigndate = resigndate
        self.is_bonus = is_bonus
        self.bonus = bonus
        self.worked_days = 30
        self.salary_per_day = self.gross / 30

    #Can update bank details for user
    def update_bank_details(self, bank_account_number, bank_account_name):
        self.bank_account_number = bank_account_number
        self.bank_account_name = bank_account_name

    def show(self):
        print(f"Name: {self.name}")
        print(f"ID: {self.id}")
        print(f"Role: {self.role}")
        print(f"Gross Salary: {self.gross}")
        print(f"Basic Salary: {self.basic}")
        print(f"HRA: {self.hra}")
        print(f"Allowance: {self.allowance}")
        print(f"PF: {self.pf}")
        print(f"TDS: {self.tds}")
        print(f"Payslips: {self.payslips}")
        print(f"Is Active: {self.is_active}")

    #Alternate use case A2: Mid join/Resign
    def if_exception(self):
        if self.resigndate and (date.today() - self.resigndate).days < 30:
            self.worked_days = 30 - (date.today() - self.resigndate).days
            return True
        if (date.today() - self.joindate).days < 30:
            self.worked_days = (date.today() - self.resigndate).days
            return True
        return False

    def calculate_net_salary(self):
        if self.if_exception():
            net_salary = self.salary_per_day * self.worked_days - self.pf - self.esic - self.tds
        else:
            net_salary = self.gross - self.pf - self.esic - self.tds
        #Alternate use case A1: Extra leave deductions
        extra_deductions = self.leavedays * self.salary_per_day if self.leavedays else 0
        net_salary -= extra_deductions
        #Alternate use case A3: Bonus addition
        if self.is_bonus:
            net_salary += self.bonus
        return net_salary

    def generate_payslip(self, month, year):
        net_salary = self.calculate_net_salary()
        payslip = {
            "month": month,
            "year": year,
            "gross": self.gross,
            "basic": self.basic,
            "hra": self.hra,
            "allowance": self.allowance,
            "pf": self.pf,
            "esic": self.esic,
            "tds": self.tds,
            "net_salary": net_salary
        }
        #Exception Flow E2: Negative net salary due to deductions
        if net_salary < 0:
            payslip["net_salary"] = -1
            payslip["note"] = "Net salary is negative due to deductions. Please contact HR."
            return payslip
        self.payslips.append(payslip)
        return payslip
    
    def get_payslips(self):
        return self.payslips
    
class Payroll:

    payroll_ids = []

    def __init__(self):
        while True:
            payroll_id = random.randint(1000, 9999)
            if payroll_id not in Payroll.payroll_ids:
                Payroll.payroll_ids.append(payroll_id)
                break
        self.payroll_id = payroll_id
        self.created_at = date.today()
        self.created_by = None
        self.is_pending = True
        self.approved_at = None
        self.approved_by = None
        self.users = []

    def add_user(self, user):
        self.users.append(user)

    def generate_payroll(self, month, year):
        payroll = []
        alerts = []
        payroll_summary = {
            "payroll":payroll,
            "alerts":alerts
        }
        for user in self.users:
            payslip = user.generate_payslip(month, year)
            if user.is_active and user.bank_account_number and user.bank_account_name:
                if payslip["net_salary"] == -1:
                    alerts.append(f"Alert for {user.name}: {payslip['note']}")
                    continue
                payroll.append(payslip)
            #Exception Flow E1: Inactive user with pending payroll
            elif user.is_active:
                print(f"User {user.name} has incomplete bank details. Skipping salary transfer.")
                alerts.append(f"Alert for {user.name}: Incomplete bank details. Payroll not generated.")
            else:
                payroll.append(payslip)

        return payroll_summary
        
    
class HR(User):
    def __init__(self, name, id, role, gross, is_insured, tdspercent, bank_account_number, bank_account_name, joindate, bonus, is_bonus=False, is_active=True, leavedays=None,resigndate=None):
        super().__init__(name, id, role, gross, is_insured, tdspercent, bank_account_number, bank_account_name, joindate, bonus)
        self.is_bonus = is_bonus
        self.is_active = is_active
        self.leavedays = leavedays
        self.resigndate = resigndate
        self.alerts = []

    def show(self):
        super().show()
        print(f"Alerts: {self.alerts}")

    def add_alert(self, alert):
        self.alerts.append(alert)

    #only creates payroll and not adds it
    def create_payroll(self, month, year):
        payroll = Payroll()
        payroll.created_by = self.name
        for user in self.users:
            payroll.add_user(user)
        payroll_summary = payroll.generate_payroll(month, year)
        
        self.alerts.extend(payroll_summary["alerts"])
        return payroll_summary["payroll"]
    
    
class FinanceOfficer(User):
    def __init__(self, name, id, role, gross, is_insured, tdspercent, bank_account_number, bank_account_name, joindate, bonus, is_bonus=False, is_active=True, leavedays=None,resigndate=None):
        super().__init__(name, id, role, gross, is_insured, tdspercent, bank_account_number, bank_account_name, joindate, bonus)
        self.is_bonus = is_bonus
        self.is_active = is_active
        self.leavedays = leavedays
        self.resigndate = resigndate
        self.pending_payrolls = []
        self.approved_payrolls = []

    def show_pending_payrolls(self):
        return self.pending_payrolls
    
    def approve_payroll(self, payroll):
        if payroll.is_pending:
            payroll.is_pending = False
            payroll.approved_at = date.today()
            payroll.approved_by = self.name
            self.approved_payrolls.append(payroll)
            self.pending_payrolls.remove(payroll)
    
class PayrollStorage:
    def __init__(self):
        self.storage = {}
    
    def store_payroll(self, payroll_id, payroll, finance_officer, hr):
        self.storage[payroll_id] = {
            "payroll": payroll,
            "finance_officer": finance_officer,
            "hr": hr
        }
    
    def get_payroll(self, payroll_id):
        return self.storage.get(payroll_id)
    
    def get_all_payrolls(self):
        return self.storage
    
    def remove_payroll(self, payroll_id):
        if payroll_id in self.storage:
            del self.storage[payroll_id]


def main():
    """Master function to run the Employee Payroll System"""
    storage = PayrollStorage()
    users = []
    hr = None
    finance_officer = None
    payrolls=[]
    
    while True:
        print("\n=== Employee Payroll System ===")
        print("1. Add Employee")
        print("2. Add HR")
        print("3. Add Finance Officer")
        print("4. Create Payroll")
        print("5. View Pending Payrolls")
        print("6. Approve Payroll")
        print("7. View Employee Details")
        print("8. View Payslips")
        print("9. Update Bank Details")
        print("10. View HR Alerts")
        print("11. Exit")
        
        choice = input("Enter your choice: ").strip()
        
        if choice == "1":
            name = input("Enter employee name: ")
            emp_id = input("Enter employee ID: ")
            role = input("Enter role: ")
            gross = float(input("Enter gross salary: "))
            is_insured = input("Is insured? (yes/no): ").lower() == "yes"
            tds_percent = float(input("Enter TDS percentage: "))
            join_date_str = input("Enter join date (YYYY-MM-DD): ")
            leavedays = int(input("Enter number of leave days (if any): "))
            join_date = date.fromisoformat(join_date_str)
            bonus = float(input("Enter bonus amount: "))
            is_bonus = input("Has bonus? (yes/no): ").lower() == "yes"
            resign_date_str = input("Enter resign date (YYYY-MM-DD) if applicable, else leave blank: ")
            resigndate = date.fromisoformat(resign_date_str) if resign_date_str else None
            user = User(name, emp_id, role, gross, is_insured, tds_percent, join_date, bonus, is_bonus, leavedays=leavedays, resigndate=resigndate)
            users.append(user)
            print("Employee added successfully!")
        
        elif choice == "2":
            name = input("Enter HR name: ")
            emp_id = input("Enter HR ID: ")
            gross = float(input("Enter gross salary: "))
            is_insured = input("Is insured? (yes/no): ").lower() == "yes"
            tds_percent = float(input("Enter TDS percentage: "))
            bank_acc = input("Enter bank account number: ")
            bank_name = input("Enter bank account name: ")
            join_date_str = input("Enter join date (YYYY-MM-DD): ")
            join_date = date.fromisoformat(join_date_str)
            bonus = float(input("Enter bonus amount: "))
            
            hr = HR(name, emp_id, "HR", gross, is_insured, tds_percent, bank_acc, bank_name, join_date, bonus)
            print("HR added successfully!")
        
        elif choice == "3":
            name = input("Enter Finance Officer name: ")
            emp_id = input("Enter Finance Officer ID: ")
            gross = float(input("Enter gross salary: "))
            is_insured = input("Is insured? (yes/no): ").lower() == "yes"
            tds_percent = float(input("Enter TDS percentage: "))
            bank_acc = input("Enter bank account number: ")
            bank_name = input("Enter bank account name: ")
            join_date_str = input("Enter join date (YYYY-MM-DD): ")
            join_date = date.fromisoformat(join_date_str)
            bonus = float(input("Enter bonus amount: "))
            
            finance_officer = FinanceOfficer(name, emp_id, "Finance Officer", gross, is_insured, tds_percent, bank_acc, bank_name, join_date, bonus)
            print("Finance Officer added successfully!")
        
        elif choice == "4":
            if not hr:
                print("HR not found!")
                continue
            if not finance_officer:
                print("Finance Officer not found!")
                continue
            month = input("Enter month: ")
            year = input("Enter year: ")
            #Exception Flow E3: Duplicate payroll creation for same month and year
            if [month, year] in payrolls:
                print("Payroll for this month and year already exists!")
                continue
            payroll = Payroll()
            payroll.created_by = hr.name
            for user in users:
                payroll.add_user(user)
            payslips = payroll.generate_payroll(month, year)
            finance_officer.pending_payrolls.append(payroll)
            storage.store_payroll(payroll.payroll_id, payroll, finance_officer, hr)
            print(f"Payroll created with ID: {payroll.payroll_id}")
        
        elif choice == "5":
            if not finance_officer:
                print("Finance Officer not found!")
                continue
            pending = finance_officer.show_pending_payrolls()
            if pending:
                for p in pending:
                    print(f"Payroll ID: {p.payroll_id}, Created by: {p.created_by}, Status: Pending")
            else:
                print("No pending payrolls!")
        
        elif choice == "6":
            if not finance_officer:
                print("Finance Officer not found!")
                continue
            payroll_id = int(input("Enter payroll ID to approve: "))
            payroll_data = storage.get_payroll(payroll_id)
            if payroll_data:
                finance_officer.approve_payroll(payroll_data["payroll"])
                print("Payroll approved successfully!")
            else:
                print("Payroll not found!")
        
        elif choice == "7":
            emp_id = input("Enter employee ID: ")
            for user in users:
                if user.id == emp_id:
                    user.show()
                    break
            else:
                print("Employee not found!")
        
        elif choice == "8":
            emp_id = input("Enter employee ID: ")
            for user in users:
                if user.id == emp_id:
                    payslips = user.get_payslips()
                    if payslips:
                        for payslip in payslips:
                            print(payslip)
                    else:
                        print("No payslips found!")
                    break
            else:
                print("Employee not found!")
        
        elif choice == "9":
            emp_id = input("Enter employee ID: ")
            for user in users:
                if user.id == emp_id:
                    bank_acc = input("Enter new bank account number: ")
                    while(str(bank_acc)!=12):
                        bank_acc = input("Invalid bank number. Enter new bank account number: ")
                    bank_name = input("Enter new bank account name: ")
                    user.update_bank_details(bank_acc, bank_name)
                    print("Bank details updated successfully!")
                    break
            else:
                print("Employee not found!")
        
        elif choice == "10":
            if not hr:
                print("HR not found!")
                continue
            if hr.alerts:
                print("\n=== HR Alerts ===")
                for alert in hr.alerts:
                    print(f"- {alert}")
            else:
                print("No alerts!")
        
        elif choice == "11":
            print("Exiting...")
            break
        
        else:
            print("Invalid choice!")



if __name__ == "__main__":
    main()