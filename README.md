# Mapping Mobile Broadband Gaps in Nigeria

How did mobile internet performance in Nigeria change between Q3 2024 and Q3 2026, and how large are the differences between states?

## Key findings

| Test-weighted average | Q3 2024 | Q3 2025 | Q3 2026 |
|---|---|---|---|
| Download, all tiles (Mbps) | 48.48 | 50.56 | 39.42 |
| Download, same 4,061 tiles (Mbps) | 55.56 | 62.23 | 53.60 |
| Upload, all tiles (Mbps) | 15.78 | 17.98 | 14.78 |
| Latency, all tiles (ms) | 53.51 | 57.58 | 55.33 |
| Speed tests | 41,672 | 58,907 | 160,718 |

- Download speed across all tiles fell by 18.7% from 2024 to 2026, but by only 3.5% in locations measured in all three years. This suggests that changes in where tests were taken explain much of the headline fall.
- Within those same locations, speed still fell 13.9% between 2025 and 2026.
- In 2026, Abuja (58.78 Mbps) was about 3.7 times faster than Ebonyi (16.04 Mbps).

## Maps and charts

![Download speed by state](results/maps.png)
![State ranking](results/state_ranking.png)
![National trend](results/national_trend.png)

## Method

1. Load Ookla mobile performance tiles for Q3 of each year.
2. Assign each tile to a state using the tile centre and geoBoundaries ADM1 polygons.
3. Compute averages weighted by the number of tests.
4. Repeat for tiles present in all three years.
5. Flag states with fewer than 100 tests in any year.

## Run it

1. `pip install -r requirements.txt`
2. Download the three shapefile zips into this folder (do not unzip):
   - `https://ookla-open-data.s3.amazonaws.com/shapefiles/performance/type=mobile/year=2024/quarter=3/2024-07-01_performance_mobile_tiles.zip`
   - the same path for `year=2025` / `2025-07-01` and `year=2026` / `2026-07-01`
3. `python nigeria_mobile_analysis.py`

## Limitations

- Tests are user-initiated, so they do not represent all people or places.
- Operators and 4G/5G are not separated.
- Three quarterly snapshots are not a continuous trend.
- The same-tile comparison still uses each year's test counts as weights.
- The analysis shows where performance differs, not why.

## Credits and licence

- Speedtest by Ookla Global Fixed and Mobile Network Performance Maps, based on Ookla data for Q3 2024, Q3 2025 and Q3 2026, accessed December 2026. https://github.com/teamookla/ookla-open-data (CC BY-NC-SA 4.0). Ookla trademarks used under license and reprinted with permission.
- State boundaries: geoBoundaries (https://www.geoboundaries.org).
