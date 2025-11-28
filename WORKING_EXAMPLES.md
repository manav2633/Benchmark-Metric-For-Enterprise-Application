# Enterprise MAS Bench - Working Examples

## ⚠️ Error You Made
You typed: `python src/evaluate_run.py results/<file>.json experiments/<scenario>.json`

**Problem**: `<file>` and `<scenario>` are PLACEHOLDERS - you must replace them with actual filenames!

## ✓ Correct Examples

### Example 1: Evaluate a Specific Result
```powershell
# Set PYTHONPATH first
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Use ACTUAL filenames (from ls results/)
python src/evaluate_run.py results/p3_logistics_20251128_203736.json experiments/examples/p3_logistics.json
```

### Example 2: Evaluate Generated Scenario Results
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Match result file to its source scenario
python src/evaluate_run.py results/p3_n2_t5_d24_s143_20251128_205313.json experiments/generated/p3_seed_143.json
```

## ✓ EASY WAY - Use Automated Scripts!

### 1. Run All Experiments
```powershell
.\run_all_experiments.ps1
```

### 2. Evaluate All Results
```powershell
.\evaluate_all_results.ps1
```

### 3. Visualize Everything
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'
python scripts/visualize_results.py results/*.json
```

## Current Files Available

### Result Files (in results/)
```
p1_procurement_20251128_195547.json
p1_procurement_n1_t8_d5_s102_20251128_205828.json
p3_logistics_20251128_203736.json
p3_logistics_n5_t9_d28_s2033_20251128_205828.json
... and more
```

### Scenario Files (in experiments/)
```
experiments/examples/p1_procurement.json
experiments/examples/p2_ticket.json
experiments/examples/p3_logistics.json

experiments/generated/p3_seed_42.json
experiments/generated/p3_seed_143.json
... and more
```

## Manual Evaluation Examples

### Evaluate Example Scenarios
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Logistics
python src/evaluate_run.py results/p3_logistics_20251128_203736.json experiments/examples/p3_logistics.json

# Procurement  
python src/evaluate_run.py results/p1_procurement_20251128_195547.json experiments/examples/p1_procurement.json
```

### Evaluate Generated Scenarios
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Find matching pairs
ls results/*.json | Select-Object Name

# Then evaluate (example):
python src/evaluate_run.py results/p3_logistics_n5_t9_d28_s2033_20251128_205828.json experiments/generated/p3_seed_2033.json
```

## View Results

### See Leaderboard
```powershell
cat paper/tables/leaderboard.csv
```

### Open Visualizations
```powershell
# Open figures
start paper/figures/gantt_chart.pdf
start paper/figures/metrics_barplot.pdf

# Or PNG versions
start paper/figures/gantt_chart.png
```

## Troubleshooting

### "No module named 'src'"
**Fix**: Set PYTHONPATH
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'
```

### "Invalid argument: results/<file>.json"
**Fix**: Replace `<file>` with actual filename
```powershell
# WRONG:
python src/evaluate_run.py results/<file>.json experiments/<scenario>.json

# RIGHT:
python src/evaluate_run.py results/p3_logistics_20251128_203736.json experiments/examples/p3_logistics.json
```

### "FileNotFoundError"
**Fix**: Check file exists
```powershell
ls results/  # See what result files exist
ls experiments/examples/  # See what scenario files exist
```
