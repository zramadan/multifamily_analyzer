from models.proforma import ProFormaModel

class ProFormaController:
    def __init__(self):
        self.model = ProFormaModel()

    def set_inputs(self, exit_cap_rate):
        self.model.set_inputs(exit_cap_rate)

    def project(self, noi_year1, rent_growth=0.03, expense_growth=0.02):
        return self.model.project_5_years(noi_year1, rent_growth, expense_growth)

    def exit_value(self, noi_year5):
        return self.model.exit_value(noi_year5)

    def irr(self, cash_flows):
        return self.model.irr(cash_flows)

    def equity_multiple(self, cash_flows):
        return self.model.equity_multiple(cash_flows)
