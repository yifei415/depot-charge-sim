# Electric bus depot charging simulator

Three buses need to charge before departure, but the depot can draw only 60 kW. Can changing which bus charges first make every departure feasible?

This standalone Python example uses a fictional timetable. Run both policies on the same visits to compare readiness, unmet energy demand and peak grid power.

| Policy | Buses ready | Unmet demand | Peak power |
| --- | ---: | ---: | ---: |
| First arrival first | 2 of 3 | 25 kWh | 60 kW |
| Earliest departure first | 3 of 3 | 0 kWh | 60 kW |

Bus A arrives first and needs 40 minutes at full power. Under FIFO, it occupies the entire power budget until minute 40, exactly when bus B leaves. Ordering by departure lets B charge from minute 10 to minute 35. A can finish later and still meet its deadline.

## Run the example

From the repository root, with Python 3.8 or newer:

```bash
python depot.py examples/morning.csv --cap-kw 60 --trace load.csv
python -m unittest -v
```

The command prints the shortfall for each bus that misses its energy target. The optional trace contains the average depot power in each minute under both policies. Try a cap of 120 kW to see how much of the original shortfall came from contention for power.

## Model assumptions

Each CSV row represents one visit. Arrival and departure are integer minutes from the start of the shift. Energy demand is the additional kWh needed before departure. Each bus has its own connector with a fixed maximum charging rate. The scheduler shares the site power budget in priority order, reallocating unused capacity each minute. A bus can charge during its arrival minute and leaves at the start of its departure minute. Charging efficiency is assumed to be 100%.

[Simulation and CLI](depot.py) · [Example timetable](examples/morning.csv) · [Regression tests](test_depot.py)
