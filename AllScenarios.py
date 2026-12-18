"""Compare planting before and after learning the yields."""

from farmer import compare, header, read_instance, show


def main():
    shared, informed, perfect, vpi = compare(read_instance())
    header()
    show("Shared plan", shared)
    for scenario, plan in informed.items():
        show(scenario.title(), plan)
    print(f"Expected profit with perfect information: ${perfect:,.2f}")
    print(f"Value of perfect information: ${vpi:,.2f}")


if __name__ == "__main__":
    main()
