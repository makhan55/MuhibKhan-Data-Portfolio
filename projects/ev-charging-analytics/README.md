# Electric Vehicle Charging Analytics and Predictive Modeling

**CDS 411 Final Project | Fall 2026**

This project looks at how a battery's state of charge (SOC) affects DC fast-charging duration. Using a published charging profile for the Honda Prologue AWD, the analysis compares a constant-power model, a reduced charging curve, and a full variable-power curve to understand how accounting for the charging curve changes the estimated time.

## Methods

- Reviewed 101 published SOC checkpoints and their charging power and time values.
- Used numerical integration (RK4) and compared it against the analytical solution for piecewise-linear power.
- Analyzed charging durations under different assumptions for battery capacity, starting SOC, target SOC and charger limits.
- Compared the modeled durations with published specifications and external charging observations.

**Tools:** Python, mathematical modeling, numerical methods, Matplotlib.

## Results

| Model | Mean absolute reconstruction error |
|---|---:|
| Constant 150 kW | 5.478 min |
| Reduced power curve | 2.122 min |
| Full power curve | 0.063 min |

![Charging curve model comparison](model-error-comparison.png)

The full model reduced reconstruction error by 98.85% compared with the constant-power baseline using the source-implied 91 kWh assumption. This measures the fit to the same charging profile; independent charging sessions would be needed to establish real-world prediction accuracy.

[External benchmark comparison](external-benchmark-comparison.png) | [Reconstruction results](reported-reconstruction.csv) | [External benchmark results](reported-external-comparison.csv)

## Running the reference model

```bash
python run_analysis.py --demo
python -m unittest discover -s . -p "test_*.py" -v
python -m pip install -r requirements.txt
python plot_summary.py
```

The demo uses an invented curve to demonstrate the computational methods. The actual published curve is not included. See [input data](DATA.md) and [sources and attribution](SOURCES.md) for the input schema, original study references, capacity assumptions and limitations. The portfolio code is a separate reference implementation of the academic case study.
