from heapq import heappop, heappush

WIDTH = 3
CELLS = WIDTH * WIDTH
FINISHED = "123456780"


def build_swaps():
    table = []
    for spot in range(CELLS):
        row, col = divmod(spot, WIDTH)
        choices = []
        if row > 0:
            choices.append(("Up", spot - WIDTH))
        if row < WIDTH - 1:
            choices.append(("Down", spot + WIDTH))
        if col > 0:
            choices.append(("Left", spot - 1))
        if col < WIDTH - 1:
            choices.append(("Right", spot + 1))
        table.append(choices)
    return table


SWAPS = build_swaps()


class SlidingPuzzle:
    def __init__(self, layout):
        self.layout = layout

    def can_be_solved(self):
        digits = self.layout.replace("0", "")
        flips = 0
        for position, digit in enumerate(digits):
            flips += sum(later < digit for later in digits[position + 1:])
        return flips % 2 == 0

    @staticmethod
    def remaining(layout):
        total = 0
        for spot, digit in enumerate(layout):
            if digit != "0":
                home = int(digit) - 1
                total += abs(spot // WIDTH - home // WIDTH) + abs(spot % WIDTH - home % WIDTH)
        return total

    @staticmethod
    def expand(layout):
        empty = layout.index("0")
        for label, target in SWAPS[empty]:
            tiles = list(layout)
            tiles[empty], tiles[target] = tiles[target], "0"
            yield label, "".join(tiles)

    def solve(self):
        depth = {self.layout: 0}
        parent = {}
        pending = [(self.remaining(self.layout), self.layout)]
        while pending:
            _, current = heappop(pending)
            if current == FINISHED:
                steps = []
                while current in parent:
                    previous, label = parent[current]
                    steps.append((label, current))
                    current = previous
                return steps[::-1]
            for label, following in self.expand(current):
                distance = depth[current] + 1
                if following not in depth or distance < depth[following]:
                    depth[following] = distance
                    parent[following] = (current, label)
                    heappush(pending, (distance + self.remaining(following), following))


def render(layout):
    border = "+---" * WIDTH + "+"
    print(border)
    for start in range(0, CELLS, WIDTH):
        print("".join(f"| {d if d != '0' else ' '} " for d in layout[start:start + WIDTH]) + "|")
        print(border)


def main():
    entry = input("Enter the board (9 numbers separated by spaces, 0 = empty): ").split()
    if sorted(entry) != [str(n) for n in range(CELLS)]:
        print("Invalid input: use each number from 0 to 8 exactly once")
        return
    puzzle = SlidingPuzzle("".join(entry))
    if not puzzle.can_be_solved():
        print("This board cannot be solved")
        return
    steps = puzzle.solve()
    print("Start:")
    render(puzzle.layout)
    for number, (label, layout) in enumerate(steps, start=1):
        print(f"\nStep {number}: {label}")
        render(layout)
    print(f"\nSolved in {len(steps)} steps")


if __name__ == "__main__":
    main()
