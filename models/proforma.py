import numpy as np

class ProFormaModel:
    def __init__(self):
        self.exit_cap_rate = 0.06

    def set_inputs(self, exit_cap_rate):
        self.exit_cap_rate = exit_cap_rate

    def project_5_years(self, noi_year1, rent_growth=0.03, expense_growth=0.02):
        noi = noi_year1
        results = [noi]

        for _ in range(4):
            noi = noi * (1 + rent_growth - expense_growth)
            results.append(noi)

        return results

    def exit_value(self, noi_year5):
        if self.exit_cap_rate == 0:
            return 0
        return noi_year5 / self.exit_cap_rate

    def irr(self, cash_flows):
        try:
            return np.irr(cash_flows)
        except:
            return 0

    def equity_multiple(self, cash_flows):
        invested = -cash_flows[0]
        returned = sum(cf for cf in cash_flows[1:])
        if invested == 0:
            return 0
        return returned / invested
