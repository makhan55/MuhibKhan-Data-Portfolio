# Input data

The public-facing folder includes only a clearly labeled **synthetic charging curve**. It is invented from a deterministic 120 kW plateau and taper; it is not a Honda measurement, not the EVKX curve, and not evidence of vehicle performance. The synthetic CSV illustrates the required input schema; `--demo` produces the underlying synthetic profile directly.

To reproduce the report-specific results, obtain authorization to use the 101-row dataset cited in [SOURCES.md](SOURCES.md), then keep the file outside the repository or inside the ignored `data/private/` directory. The private review bundle accompanying this draft contains the original source archive, including the input snapshot. Do not upload that archive or the raw EVKX table without confirming redistribution permission.

| Field | Unit / format | Validation |
|---|---|---|
| soc_percent | integer percentage points | all 0–100 exactly once, sorted |
| charger_power_kw | kW | finite, strictly positive |
| total_time_hms | HH:MM:SS | starts at zero and strictly increases |
| energy_into_battery_kwh | kWh | finite and strictly increases |

Original study snapshot SHA-256 (raw CSV): `ebf821f28a51d22ad3431cc1e8773c2da37ff917d7ac79a4e64c4273d26bdcb8`. Record and disclose changes if using another snapshot.
