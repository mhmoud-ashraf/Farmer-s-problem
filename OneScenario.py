"""Find the best plan for a known yield scenario."""

import argparse

from farmer import SCENARIOS, header, read_instance, show, solve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenario", choices=SCENARIOS, nargs="?", default="pessimistic")
    scenario = parser.parse_args().scenario
    header()
    show(scenario.title(), solve(read_instance(), (scenario,)))


if __name__ == "__main__":
    main()
