"""Standalone portfolio reference implementation of the report's energy model.

No textbook code copied. Input curve is supplied locally or generated synthetically;
the analytic integration checks a conventional RK4 integrator.
"""
import bisect
import csv
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Curve:
    soc: tuple
    kw: tuple
    minutes: tuple = ()
    energy: tuple = ()

    def power(self, s):
        if s <= self.soc[0]:
            return self.kw[0]
        if s >= self.soc[-1]:
            return self.kw[-1]
        j = bisect.bisect_right(self.soc, s)
        a, b = self.soc[j-1], self.soc[j]
        return self.kw[j-1] + (self.kw[j] - self.kw[j-1]) * (s-a)/(b-a)


def read_curve(path: Path) -> Curve:
    with path.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    soc, kw, times, energy = [], [], [], []
    for row in rows:
        soc.append(float(row['soc_percent']))
        kw.append(float(row['charger_power_kw']))
        parts = row['total_time_hms'].split(':')
        if len(parts) != 3:
            raise ValueError('Time must be HH:MM:SS')
        h, m, s = map(float, parts)
        if h < 0 or not 0 <= m < 60 or not 0 <= s < 60:
            raise ValueError('Invalid time')
        times.append(h*60 + m + s/60)
        energy.append(float(row['energy_into_battery_kwh']))
    if soc != list(range(101)):
        raise ValueError('Require exactly one ordered row for each integer SOC 0–100')
    if not all(math.isfinite(x) for x in kw + times + energy):
        raise ValueError('All values must be finite')
    if min(kw) <= 0 or times[0] != 0 or energy[0] < 0:
        raise ValueError('Invalid power or initial values')
    if any(b <= a for series in (times, energy) for a, b in zip(series, series[1:])):
        raise ValueError('Time and energy must strictly increase')
    return Curve(tuple(soc), tuple(kw), tuple(times), tuple(energy))


def models(curve, constant_kw=150, spacing=10):
    if constant_kw <= 0 or spacing <= 0 or 100 % spacing:
        raise ValueError('Invalid model settings')
    anchors = tuple(range(0, 101, spacing))
    return {'constant': Curve((0, 100), (constant_kw, constant_kw)),
            'reduced': Curve(anchors, tuple(curve.power(s) for s in anchors)),
            'full': curve}


def check(start, target, capacity, efficiency, multiplier, cap):
    if not 0 <= start <= target <= 100:
        raise ValueError('Require 0 <= start <= target <= 100')
    if not all(math.isfinite(v) for v in (capacity, efficiency, multiplier)):
        raise ValueError('Parameters must be finite')
    if capacity <= 0 or not 0 < efficiency <= 1 or not 0 < multiplier <= 1 or not cap > 0:
        raise ValueError('Invalid capacity, efficiency, multiplier or cap')


def exact_minutes(curve, start, target, capacity=85, efficiency=.95,
                  multiplier=1., cap=math.inf):
    """Integrate reciprocal piecewise-linear power, splitting at cap crossings."""
    check(start, target, capacity, efficiency, multiplier, cap)
    knots = [start] + [x for x in curve.soc if start < x < target] + [target]
    total = 0.
    for lo, hi in zip(knots, knots[1:]):
        p, q = curve.power(lo), curve.power(hi)
        bounds = [lo, hi]
        if min(p,q) < cap < max(p,q):
            bounds.insert(1, lo+(hi-lo)*(cap-p)/(q-p))
        for a, b in zip(bounds, bounds[1:]):
            p0 = min(curve.power(a), cap)*multiplier
            p1 = min(curve.power(b), cap)*multiplier
            delta = p1-p0
            total += (b-a)/p0 if abs(delta) < 1e-10 else (b-a)*math.log1p(delta/p0)/delta
    return total*60*capacity/(100*efficiency)


def simulate(curve, start, target, capacity=85, efficiency=.95,
             multiplier=1., cap=math.inf, dt=.05, method='rk4'):
    check(start, target, capacity, efficiency, multiplier, cap)
    if not math.isfinite(dt) or dt <= 0 or method not in ('rk4','euler'):
        raise ValueError('Invalid time step or method')
    def velocity(s):
        return 100*efficiency*multiplier*min(curve.power(s), cap)/(60*capacity)
    states = [(0., float(start))]
    t, s = states[0]
    while s < target:
        v1 = velocity(s)
        if method == 'rk4':
            v2 = velocity(s + dt*v1/2)
            v3 = velocity(s + dt*v2/2)
            v4 = velocity(s + dt*v3)
            ds = dt*(v1+2*v2+2*v3+v4)/6
        else:
            ds = dt*v1
        if ds <= 0 or t > 1e6 or len(states) > 2_000_000:
            raise RuntimeError('Integration failed to converge')
        fraction = min(1., (target-s)/ds)
        t += dt*fraction
        s = min(target, s+ds)
        states.append((t,s))
    return states


def cumulative_times(states, soc_values):
    t, s = zip(*states)
    out = []
    for value in soc_values:
        if value <= s[0]:
            out.append(t[0])
        elif value >= s[-1]:
            out.append(t[-1])
        else:
            j = bisect.bisect_right(s, value)
            out.append(t[j-1]+(t[j]-t[j-1])*(value-s[j-1])/(s[j]-s[j-1]))
    return out


def metrics(predictions, reference):
    if len(predictions) != len(reference) or not reference:
        raise ValueError('Equal nonempty reference and model arrays required')
    errors = [a-b for a,b in zip(predictions,reference)]
    return dict(mae_min=sum(map(abs,errors))/len(errors),
                rmse_min=math.sqrt(sum(x*x for x in errors)/len(errors)),
                max_abs_min=max(map(abs,errors)))
