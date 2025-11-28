# Enterprise MAS Bench - Quick Start Guide (FIXED)

## ⚠️ IMPORTANT: Set PYTHONPATH First!
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'
```
**Add this to every PowerShell session or add to your profile!**

## Step 1: Install Dependencies
```powershell
cd C:\Users\GUEST_USER\Downloads\MAS
pip install -r requirements.txt
```

## Step 2: Generate Scenarios
```powershell
# Set PYTHONPATH
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Generate scenarios
python experiments/generate_scenarios.py --scenario p3 --n 10 --agents_min 2 --agents_max 5 --tasks_min 5 --tasks_max 20
python experiments/generate_scenarios.py --scenario p1 --n 5 --agents_min 1 --agents_max 3 --tasks_min 3 --tasks_max 10
```

## Step 3: Run Experiments (EASY WAY)
```powershell
# Use the automated batch script
.\run_all_experiments.ps1
```

## Step 3: Run Experiments (MANUAL WAY)
```powershell
# Set PYTHONPATH
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Run single experiment
python src/run_experiment.py --scenario experiments/examples/p3_logistics.json --seed 42

# Run all generated scenarios
Get-ChildItem experiments/generated/*.json | ForEach-Object {
    python src/run_experiment.py --scenario $_.FullName --seed 42 --mode synchronous
}
```

## Step 4: Evaluate Results
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Evaluate a specific result
python src/evaluate_run.py results/p3_logistics_20251128_203736.json experiments/examples/p3_logistics.json
```

## Step 5: Visualize Results
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

# Generate all visualizations
python scripts/visualize_results.py results/*.json --output-dir paper

# View results
cat paper/tables/leaderboard.csv
ls paper/figures/
```

## Step 6: Run Tests
```powershell
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'
pytest tests/ -v
```

## Quick One-Liner
```powershell
# Complete pipeline
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'; python experiments/generate_scenarios.py --scenario p3 --n 5; Get-ChildItem experiments/generated/*.json | Select-Object -First 5 | ForEach-Object { python src/run_experiment.py --scenario $_.FullName --seed 42 }; python scripts/visualize_results.py results/*.json
```

## Permanent Fix (Optional)
Add to PowerShell profile:
```powershell
# Edit profile
notepad $PROFILE

# Add this line:
$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'
```
