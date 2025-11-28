# Batch Evaluation Script
# Automatically evaluates all results with matching scenarios

$env:PYTHONPATH = 'C:\Users\GUEST_USER\Downloads\MAS'

Write-Host "=" -ForegroundColor Cyan
Write-Host "Enterprise MAS Bench - Batch Evaluator" -ForegroundColor Cyan
Write-Host "=" -ForegroundColor Cyan

# Get all result files
$results = Get-ChildItem results/*.json -Exclude *_metrics.json

Write-Host "`nFound $($results.Count) result files to evaluate" -ForegroundColor Green

$count = 0
foreach ($result in $results) {
    $count++
    
    # Try to find matching scenario
    $scenarioFile = $null
    
    # Check if it's from generated scenarios
    if ($result.Name -match 'p(\d)_.*_s(\d+)_') {
        $template = "p$($matches[1])"
        $seed = $matches[2]
        $scenarioFile = "experiments/generated/$($template)_seed_$($seed).json"
    }
    # Check if it's from examples
    elseif ($result.Name -match 'p(\d)_(\w+)_') {
        $template = "p$($matches[1])"
        $name = $matches[2]
        $scenarioFile = "experiments/examples/$($template)_$($name).json"
    }
    
    if ($scenarioFile -and (Test-Path $scenarioFile)) {
        Write-Host "`n[$count/$($results.Count)] Evaluating: $($result.Name)" -ForegroundColor Yellow
        Write-Host "  Scenario: $scenarioFile" -ForegroundColor Gray
        python src/evaluate_run.py $result.FullName $scenarioFile
    }
    else {
        Write-Host "`n[$count/$($results.Count)] Skipping: $($result.Name) (no matching scenario)" -ForegroundColor DarkYellow
    }
}

Write-Host "`n" -ForegroundColor Green
Write-Host "Completed $count evaluations!" -ForegroundColor Green
Write-Host "`nMetrics saved to: results/*_metrics.json" -ForegroundColor Cyan
