class Unit:
    def __init__(self, unit_number, current_rent, market_rent):
        self.unit_number = unit_number
        self.current_rent = current_rent
        self.market_rent = market_rent


class UnitCollection:
    def __init__(self):
        self.units = []

    def add_unit(self, unit_number, current_rent, market_rent):
        self.units.append(Unit(unit_number, current_rent, market_rent))

    def remove_unit(self, index):
        if 0 <= index < len(self.units):
            del self.units[index]

    def total_units(self):
        return len(self.units)

    def total_current_rent(self):
        return sum(u.current_rent for u in self.units)

    def total_market_rent(self):
        return sum(u.market_rent for u in self.units)

    def average_current_rent(self):
        if not self.units:
            return 0
        return self.total_current_rent() / len(self.units)

    def average_market_rent(self):
        if not self.units:
            return 0
        return self.total_market_rent() / len(self.units)
