import math

class FinancingModel:
    def __init__(self):
        self.ltv = 0.75
        self.interest_rate = 0.06
        self.amort_years = 30

    def set_inputs(self, ltv, interest_rate, amort_years):
        self.ltv = ltv
        self.interest_rate = interest_rate
        self.amort_years = amort_years

    def loan_amount(self, purchase_price):
        return purchase_price * self.ltv

    def annual_debt_service(self, purchase_price):
        loan = self.loan_amount(purchase_price)
        r = self.interest_rate / 12
        n = self.amort_years * 12

        if r == 0:
            return loan / self.amort_years

        monthly_payment = loan * (r * (1 + r)**n) / ((1 + r)**n - 1)
        return monthly_payment * 12
