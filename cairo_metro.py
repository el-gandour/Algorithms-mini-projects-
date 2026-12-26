from heapq import heappop, heappush
from itertools import count

RIDE_COST = 2
SWITCH_COST = 5

def to_list(row):
    return [item.strip() for item in row.split(",")]

SHARED_PART = to_list("Adly Mansour, El Haykestep, Omar Ibn El Khattab, Qubaa, Hesham Barakat, El Nozha, Nadi El Shams, Alf Maskan, Heliopolis, Haroun, Al Ahram, Koleyet El Banat, Stadium, Fair Zone, Abbassia, Abdou Pasha, El Geish, Bab El Shaaria, Attaba, Nasser, Maspero, Safaa Hegazy, Kit Kat")

NETWORK_LINES = {
    "1": to_list("Helwan, Ain Helwan, Helwan University, Wadi Hof, Hadayek Helwan, El Maasara, Tora El Asmant, Kozzika, Tora El Balad, Thakanat El Maadi, Maadi, Hadayek El Maadi, Dar El Salam, El Zahraa, Mar Girgis, El Malek El Saleh, Sayeda Zeinab, Saad Zaghloul, Sadat, Nasser, Orabi, Al Shohadaa, Ghamra, El Demerdash, Manshiet El Sadr, Kobri El Qobba, Hammamat El Qobba, Saray El Qobba, Hadayek El Zaitoun, Helmeyet El Zaitoun, El Matareyya, Ain Shams, Ezbet El Nakhl, El Marg, New El Marg"),
    "2": to_list("Shubra El Kheima, Koliet El Zeraa, Mezallat, Khalafawy, St Teresa, Rod El Farag, Massara, Al Shohadaa, Attaba, Mohamed Naguib, Sadat, Opera, Dokki, El Bohooth, Cairo University, Faisal, Giza, Omm El Misryeen, Sakiat Mekki, El Mounib"),
    "3A": SHARED_PART + to_list("Sudan, Imbaba, El Bohy, El Qawmia, Ring Road, Rod El Farag Axis"),
    "3B": SHARED_PART + to_list("Tawfikia, Wadi El Nil, Gamat El Dowal, Boulak El Dakrour, Cairo University"),
}


class MetroPlanner:
    def __init__(self, lines):
        self.links = {}
        self.lines_at = {}
        for code, names in lines.items():
            for position, name in enumerate(names):
                self.lines_at.setdefault(name, []).append(code)
                around = self.links.setdefault((name, code), [])
                if position > 0:
                    around.append((names[position - 1], code))
                if position + 1 < len(names):
                    around.append((names[position + 1], code))

    def _options(self, spot):
        name, code = spot
        for other in self.links[spot]:
            yield other, RIDE_COST, 1
        for other_code in self.lines_at[name]:
            if other_code != code:
                yield (name, other_code), SWITCH_COST, 0

    def plan(self, source, target, fewest_stops=False):
        if source not in self.lines_at or target not in self.lines_at:
            raise LookupError("Station not found, check the spelling")

        def rank(totals):
            return (totals[1], totals[0]) if fewest_stops else totals

        order = count()
        best, previous, pending = {}, {}, []
        for code in self.lines_at[source]:
            best[(source, code)] = (0, 0)
            heappush(pending, ((0, 0), next(order), (source, code)))

        while pending:
            score, _, spot = heappop(pending)
            if score > rank(best[spot]):
                continue
            if spot[0] == target:
                return self._trace(previous, spot), best[spot]
            minutes, stops = best[spot]
            for other, extra_minutes, extra_stops in self._options(spot):
                totals = (minutes + extra_minutes, stops + extra_stops)
                if other not in best or rank(totals) < rank(best[other]):
                    best[other] = totals
                    previous[other] = spot
                    heappush(pending, (rank(totals), next(order), other))

    @staticmethod
    def _trace(previous, spot):
        route = [spot]
        while spot in previous:
            spot = previous[spot]
            route.append(spot)
        return route[::-1]


def describe(route, totals):
    legs = []
    for name, code in route:
        if not legs or legs[-1][0] != code:
            legs.append((code, []))
        legs[-1][1].append(name)

    print("=" * 40)
    for number, (code, names) in enumerate(legs, start=1):
        print(f"Part {number}: Line {code}")
        print("   " + " -> ".join(names))
    print("=" * 40)
    minutes, stops = totals
    print(f"Estimated time: {minutes} minutes")
    print(f"Stops to pass: {stops}")


def main():
    source = input("Boarding station: ").strip()
    target = input("Exit station: ").strip()
    choice = input("Priority (time/stations) [time]: ").strip()
    try:
        describe(*MetroPlanner(NETWORK_LINES).plan(source, target, choice not in ("", "time")))
    except LookupError as problem:
        print(problem)


if __name__ == "__main__":
    main()
