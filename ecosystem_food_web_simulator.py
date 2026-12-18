"""Ecosystem food-web simulator.

A simple Lotka-Volterra style model: producers grow logistically,
herbivores eat producers, predators eat herbivores. Run scenarios such
as removing predators to see trophic cascades in a classroom-friendly
simulation.
"""
from dataclasses import dataclass


@dataclass
class Species:
    name: str
    population: float
    growth_rate: float        # intrinsic growth per step
    carrying_capacity: float  # for producers; large for consumers
    eats: str = None          # name of prey species
    attack_rate: float = 0.0  # how strongly it suppresses prey
    conversion: float = 0.1   # prey eaten -> new predators


class Ecosystem:
    def __init__(self, species):
        self.species = {s.name: s for s in species}
        self.history = []

    def step(self):
        pops = {name: s.population for name, s in self.species.items()}
        deltas = {}
        for s in self.species.values():
            logistic = s.growth_rate * s.population * (
                1 - s.population / s.carrying_capacity)
            delta = logistic
            if s.eats and s.eats in pops:
                eaten = s.attack_rate * s.population * pops[s.eats] / 100
                delta += s.conversion * eaten * 10
                deltas[s.eats] = deltas.get(s.eats, 0) - eaten
            deltas[s.name] = deltas.get(s.name, 0) + delta
        for name, delta in deltas.items():
            species = self.species[name]
            species.population = max(0.0, species.population + delta)
        self.history.append(dict(pops))

    def run(self, steps=40):
        for _ in range(steps):
            self.step()
        return self

    def remove(self, name):
        if name in self.species:
            self.species[name].population = 0.0
        return self

    def snapshot(self):
        return {name: round(s.population, 1)
                for name, s in self.species.items()}

    def extinct(self):
        return [name for name, s in self.species.items()
                if s.population < 0.5]

    def report(self, title):
        lines = [title]
        for name, population in self.snapshot().items():
            bar = "#" * min(50, int(population / 4))
            lines.append(f"  {name:14s} {population:7.1f} {bar}")
        if self.extinct():
            lines.append(f"  Extinct/collapsed: {', '.join(self.extinct())}")
        return "\n".join(lines)


def meadow():
    return Ecosystem([
        Species("Grass", 400, 0.25, 900),
        Species("Grasshopper", 60, 0.05, 400, eats="Grass",
                attack_rate=0.6, conversion=0.08),
        Species("Frog", 25, 0.02, 200, eats="Grasshopper",
                attack_rate=0.5, conversion=0.06),
        Species("Snake", 8, 0.01, 80, eats="Frog",
                attack_rate=0.4, conversion=0.05),
    ])


def compare_scenarios(steps=60):
    baseline = meadow().run(steps)
    no_snakes = meadow().remove("Snake").run(steps)
    drought = meadow()
    drought.species["Grass"].carrying_capacity = 350
    drought.run(steps)
    return [baseline.report("Baseline meadow:"),
            no_snakes.report("Snakes removed (trophic cascade):"),
            drought.report("Drought (grass capacity halved):")]


if __name__ == "__main__":
    for report in compare_scenarios():
        print(report)
        print()
