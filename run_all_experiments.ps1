# Batch Experiment Runner
# Sets PYTHONPATH and runs multiple experiments

$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

Write-Host "=" -ForegroundColor Cyan
Write-Host "Enterprise MAS Bench - Batch Experiment Runner" -ForegroundColor Cyan
Write-Host "=" -ForegroundColor Cyan

# Get scenarios
$scenarios = Get-ChildItem experiments/generated/*.json
Write-Host "`nFound $($scenarios.Count) generated scenarios" -ForegroundColor Green

# Run experiments
$count = 0
foreach ($scenario in $scenarios) {
    $count++
    Write-Host "`n[$count/$($scenarios.Count)] Running: $($scenario.Name)" -ForegroundColor Yellow
    python src/run_experiment.py --scenario $scenario.FullName --seed 42 --mode synchronous
}

Write-Host "`n" -ForegroundColor Green
Write-Host "Completed $count experiments!" -ForegroundColor Green
Write-Host "`nResults in: results/" -ForegroundColor Cyan
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Evaluate: python src/evaluate_run.py results/<file>.json experiments/<scenario>.json" -ForegroundColor White
Write-Host "  2. Visualize: python scripts/visualize_results.py results/*.json" -ForegroundColor White
