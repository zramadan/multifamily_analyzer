import json

class SaveLoadService:
    def __init__(self, acquisition_ctrl, renovation_ctrl, financing_ctrl, proforma_ctrl):
        self.acq = acquisition_ctrl
        self.reno = renovation_ctrl
        self.fin = financing_ctrl
        self.pro = proforma_ctrl

    def save(self, filename):
        data = {
            "purchase_price": self.acq.purchase_price,
            "vacancy_rate": self.acq.vacancy_rate,
            "expense_ratio": self.acq.expense_ratio,

            "units": [
                {
                    "unit_number": u.unit_number,
                    "current_rent": u.current_rent,
                    "market_rent": u.market_rent
                }
                for u in self.acq.units.units
            ],

            "renovation": {
                "total_budget": self.reno.model.total_budget,
                "cost_per_unit": self.reno.model.cost_per_unit,
                "rent_lift": self.reno.model.rent_lift,
                "timeline_months": self.reno.model.timeline_months
            },

            "financing": {
                "ltv": self.fin.model.ltv,
                "interest_rate": self.fin.model.interest_rate,
                "amort_years": self.fin.model.amort_years
            },

            "proforma": {
                "exit_cap_rate": self.pro.model.exit_cap_rate
            }
        }

        with open(filename, "w") as f:
            json.dump(data, f, indent=4)

    def load(self, filename):
        with open(filename, "r") as f:
            data = json.load(f)

        # Acquisition
        self.acq.set_purchase_price(data["purchase_price"])
        self.acq.set_financial_inputs(
            data["vacancy_rate"],
            data["expense_ratio"]
        )

        # Units
        self.acq.units.units.clear()
        for u in data["units"]:
            self.acq.add_unit(
                u["unit_number"],
                u["current_rent"],
                u["market_rent"]
            )

        # Renovation
        ren = data["renovation"]
        self.reno.set_inputs(
            ren["total_budget"],
            ren["cost_per_unit"],
            ren["rent_lift"],
            ren["timeline_months"]
        )

        # Financing
        fin = data["financing"]
        self.fin.set_inputs(
            fin["ltv"],
            fin["interest_rate"],
            fin["amort_years"]
        )

        # Proforma
        self.pro.set_inputs(
            data["proforma"]["exit_cap_rate"]
        )
