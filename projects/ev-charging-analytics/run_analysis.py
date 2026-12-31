"""Run a reproducible charging analysis; --demo is synthetic, not vehicle evidence."""
import argparse
import csv
import json
from pathlib import Path
from charging import Curve, read_curve, models, simulate, cumulative_times, metrics, exact_minutes

ROOT = Path(__file__).resolve().parent


def demo_curve():
    # Deliberately invented 120→30 kW taper with an off-anchor knee. Reference times are mathematically generated.
    s = tuple(range(101))
    power = tuple(120. if i <= 43 else 120 - 90*(i-43)/57 for i in s)
    c = Curve(s,power)
    times = tuple(exact_minutes(c, 0, i, capacity=91) for i in s)
    return Curve(s,power,times,tuple(.91*i for i in s))


def write(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--demo', action='store_true')
    group.add_argument('--curve', type=Path)
    p.add_argument('--out', type=Path, default=ROOT/'outputs')
    args = p.parse_args()
    settings = json.loads((ROOT/'scenarios.json').read_text())
    mode = 'synthetic_demo' if args.demo else 'user_supplied_curve'
    c = demo_curve() if args.demo else read_curve(args.curve)
    modelset = models(c, settings['constant_kw'], settings['anchor_spacing'])
    kwargs = dict(efficiency=settings['efficiency'], dt=settings['time_step_minutes'])
    reconstruction, grid, windows, caps, convergence = [], [], [], [], []
    for name, model in modelset.items():
        states = simulate(model,0,100,capacity=settings['source_reconstruction_capacity_kwh'],**kwargs)
        reconstruction.append(dict(mode=mode,model=name,**metrics(cumulative_times(states,c.soc),c.minutes)))
        for capacity in settings['sensitivity_capacities_kwh']:
            for start,target in settings['windows']:
                windows.append(dict(mode=mode,model=name,capacity_kwh=capacity,start=start,target=target,
                    minutes=simulate(model,start,target,capacity=capacity,**kwargs)[-1][0]))
    for start in settings['start_soc']:
        for target in settings['target_soc']:
            grid.append(dict(mode=mode,start=start,target=target,
                minutes=simulate(c,start,target,capacity=settings['vehicle_capacity_kwh'],**kwargs)[-1][0]))
    for cap in settings['charger_caps_kw']:
        for target in settings['target_soc']:
            caps.append(dict(mode=mode,cap_kw=cap,start=10,target=target,
                minutes=simulate(c,10,target,capacity=settings['vehicle_capacity_kwh'],cap=cap,**kwargs)[-1][0]))
    exact = exact_minutes(c,10,90,capacity=settings['vehicle_capacity_kwh'],efficiency=settings['efficiency'])
    for method in ('rk4','euler'):
        for step in (1,.1,.05,.01):
            minutes=simulate(c,10,90,capacity=settings['vehicle_capacity_kwh'],
               efficiency=settings['efficiency'],dt=step,method=method)[-1][0]
            convergence.append(dict(mode=mode,method=method,dt_min=step,minutes=minutes,error_seconds=60*abs(minutes-exact)))
    args.out.mkdir(parents=True,exist_ok=True)
    for name,rows in [('reconstruction',reconstruction),('windows',windows),('scenario_grid',grid),
                      ('charger_caps',caps),('convergence',convergence)]:
        write(args.out/f'{name}.csv',rows)
    print(json.dumps({'mode':mode,'checkpoints':len(c.soc),'reconstruction':reconstruction,
                      'exact_10_90_minutes':exact},indent=2))
    print(f'Outputs: {args.out}')


if __name__ == '__main__':
    main()
