from models.renovation import RenovationModel

class RenovationController:
    def __init__(self):
        self.model = RenovationModel()

    def set_inputs(self, total_budget, cost_per_unit, rent_lift, timeline_months):
        self.model.set_inputs(total_budget, cost_per_unit, rent_lift, timeline_months)

    def total_rent_lift(self, units):
        return self.model.total_rent_lift(units)
