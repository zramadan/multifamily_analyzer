class RenovationModel:
    def __init__(self):
        self.total_budget = 0
        self.cost_per_unit = 0
        self.rent_lift = 0
        self.timeline_months = 12

    def set_inputs(self, total_budget, cost_per_unit, rent_lift, timeline_months):
        self.total_budget = total_budget
        self.cost_per_unit = cost_per_unit
        self.rent_lift = rent_lift
        self.timeline_months = timeline_months

    def total_rent_lift(self, units):
        return units * self.rent_lift
