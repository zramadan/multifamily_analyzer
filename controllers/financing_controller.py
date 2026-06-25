from models.financing import FinancingModel

class FinancingController:
    def __init__(self):
        self.model = FinancingModel()

    def set_inputs(self, ltv, interest_rate, amort_years):
        self.model.set_inputs(ltv, interest_rate, amort_years)

    def loan_amount(self, purchase_price):
        return self.model.loan_amount(purchase_price)

    def annual_debt_service(self, purchase_price):
        return self.model.annual_debt_service(purchase_price)
