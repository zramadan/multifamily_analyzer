from models.units import UnitCollection
from models.financials import FinancialModel

class AcquisitionController:
    def __init__(self):
        self.units = UnitCollection()
        self.financials = FinancialModel()

        self.purchase_price = 0
        self.vacancy_rate = 0.05
        self.expense_ratio = 0.45

    def set_purchase_price(self, price):
        self.purchase_price = price

    def set_financial_inputs(self, vacancy_rate, expense_ratio):
        self.vacancy_rate = vacancy_rate
        self.expense_ratio = expense_ratio
        self.financials.set_inputs(vacancy_rate, expense_ratio)

    def add_unit(self, unit_number, current_rent, market_rent):
        self.units.add_unit(unit_number, current_rent, market_rent)

    def remove_unit(self, index):
        self.units.remove_unit(index)

    def compute_year1_noi(self):
        gpr = self.financials.annual_gpr(self.units.total_current_rent())
        egi = self.financials.annual_egi(gpr)
        expenses = self.financials.annual_expenses(egi)
        return self.financials.noi(egi, expenses)
