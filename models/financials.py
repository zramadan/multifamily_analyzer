class FinancialModel:
    def __init__(self):
        self.vacancy_rate = 0.05
        self.expense_ratio = 0.45

    def set_inputs(self, vacancy_rate, expense_ratio):
        self.vacancy_rate = vacancy_rate
        self.expense_ratio = expense_ratio

    def annual_gpr(self, total_current_rent):
        return total_current_rent * 12

    def annual_egi(self, gpr):
        return gpr * (1 - self.vacancy_rate)

    def annual_expenses(self, egi):
        return egi * self.expense_ratio

    def noi(self, egi, expenses):
        return egi - expenses

    def dscr(self, noi, annual_debt_service):
        if annual_debt_service == 0:
            return 0
        return noi / annual_debt_service

    def cash_flow(self, noi, annual_debt_service):
        return noi - annual_debt_service
