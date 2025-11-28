"""
Publication-Quality Results Visualization Script

Usage:
    python scripts/visualize_results.py results/*.json
    python scripts/visualize_results.py results/p1_procurement_*.json --output-dir paper/
"""

import argparse
import json
import os
import glob
from typing import List, Dict, Any
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import csv

# Set publication-quality defaults
plt.rcParams['figure.dpi'] = 300
plt.rcParams['font.size'] = 10
plt.rcParams['font.family'] = 'serif'
plt.rcParams['axes.labelsize'] = 11
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['xtick.labelsize'] = 9
plt.rcParams['ytick.labelsize'] = 9
plt.rcParams['legend.fontsize'] = 9

def load_results(paths: List[str]) -> List[Dict[str, Any]]:
    """Load all result JSONs."""
    results = []
    for path in paths:
        with open(path, 'r') as f:
            results.append(json.load(f))
    return results

def create_gantt_chart(results: List[Dict[str, Any]], output_dir: str):
    """Create Gantt chart for agent activities."""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Use first result for Gantt
    result = results[0]
    history = result.get('history', [])
    
    # Extract unique agents
    agents = set()
    for step in history:
        agents.update(step.get('results', {}).keys())
    agents = sorted([a for a in agents if a != 'events'])
    
    # Color map
    colors = plt.cm.Set3(np.linspace(0, 1, len(agents)))
    agent_colors = dict(zip(agents, colors))
    
    for agent_idx, agent_name in enumerate(agents):
        for step_idx, step_data in enumerate(history):
            results_dict = step_data.get('results', {})
            if agent_name in results_dict:
                action_data = results_dict[agent_name]
                action = action_data.get('action', 'unknown')
                
                # Draw bar
                ax.barh(agent_idx, 1, left=step_idx,
                       color=agent_colors[agent_name],
                       edgecolor='black', linewidth=0.3, alpha=0.8)
                
                # Add action label (first 5 chars)
                if len(history) < 30:  # Only label if not too crowded
                    ax.text(step_idx + 0.5, agent_idx, action[:5],
                           ha='center', va='center', fontsize=7, weight='bold')
    
    ax.set_yticks(range(len(agents)))
    ax.set_yticklabels(agents)
    ax.set_xlabel('Time Step', weight='bold')
    ax.set_ylabel('Agent', weight='bold')
    ax.set_title('Agent Activity Timeline', weight='bold')
    ax.grid(True, axis='x', alpha=0.3, linestyle='--')
    ax.set_xlim(-0.5, len(history) - 0.5)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'figures', 'gantt_chart.pdf')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, bbox_inches='tight')
    plt.savefig(output_path.replace('.pdf', '.png'), bbox_inches='tight')
    plt.close()
    print(f"Gantt chart saved to {output_path}")

def create_metrics_barplot(results: List[Dict[str, Any]], output_dir: str):
    """Create bar plot with mean±std for metrics."""
    # Load metrics from result files
    metrics_by_scenario = {}
    
    for result in results:
        scenario_id = result.get('scenario_id', 'unknown')
        
        # Look for corresponding metrics file
        result_path = result.get('_source_path', '')
        if result_path:
            metrics_path = result_path.replace('.json', '_metrics.json')
            if os.path.exists(metrics_path):
                with open(metrics_path, 'r') as f:
                    metrics = json.load(f)
                    if scenario_id not in metrics_by_scenario:
                        metrics_by_scenario[scenario_id] = []
                    metrics_by_scenario[scenario_id].append(metrics)
    
    if not metrics_by_scenario:
        print("No metrics files found, skipping metrics plot")
        return
    
    # Aggregate metrics
    metric_names = ['task_success_score', 'coordination_efficiency', 'planning_optimality']
    scenarios = list(metrics_by_scenario.keys())
    
    fig, ax = plt.subplots(figsize=(8, 5))
    
    x = np.arange(len(metric_names))
    width = 0.8 / len(scenarios)
    
    for idx, scenario in enumerate(scenarios):
        values = []
        errors = []
        for metric in metric_names:
            metric_values = [m.get(metric, 0) for m in metrics_by_scenario[scenario]]
            values.append(np.mean(metric_values))
            errors.append(np.std(metric_values))
        
        offset = (idx - len(scenarios)/2 + 0.5) * width
        ax.bar(x + offset, values, width, yerr=errors,
               label=scenario, capsize=3, alpha=0.8)
    
    ax.set_ylabel('Score', weight='bold')
    ax.set_xlabel('Metric', weight='bold')
    ax.set_title('Performance Metrics (Mean ± Std)', weight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([m.replace('_', ' ').title() for m in metric_names], rotation=15, ha='right')
    ax.legend()
    ax.grid(True, axis='y', alpha=0.3, linestyle='--')
    ax.set_ylim(0, 1.1)
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'figures', 'metrics_barplot.pdf')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, bbox_inches='tight')
    plt.savefig(output_path.replace('.pdf', '.png'), bbox_inches='tight')
    plt.close()
    print(f"Metrics bar plot saved to {output_path}")

def create_leaderboard_csv(results: List[Dict[str, Any]], output_dir: str):
    """Create leaderboard CSV."""
    leaderboard = []
    
    for result in results:
        scenario_id = result.get('scenario_id', 'unknown')
        seed = result.get('seed', 0)
        steps = result.get('steps_completed', 0)
        duration = result.get('duration_seconds', 0)
        
        # Try to load metrics
        result_path = result.get('_source_path', '')
        metrics = {}
        if result_path:
            metrics_path = result_path.replace('.json', '_metrics.json')
            if os.path.exists(metrics_path):
                with open(metrics_path, 'r') as f:
                    metrics = json.load(f)
        
        leaderboard.append({
            'scenario_id': scenario_id,
            'seed': seed,
            'steps': steps,
            'duration_sec': duration,
            'task_success': metrics.get('task_success_score', 'N/A'),
            'coordination_eff': metrics.get('coordination_efficiency', 'N/A'),
            'planning_opt': metrics.get('planning_optimality', 'N/A')
        })
    
    # Sort by task_success descending
    leaderboard.sort(key=lambda x: float(x['task_success']) if x['task_success'] != 'N/A' else 0, reverse=True)
    
    output_path = os.path.join(output_dir, 'tables', 'leaderboard.csv')
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=leaderboard[0].keys())
        writer.writeheader()
        writer.writerows(leaderboard)
    
    print(f"Leaderboard CSV saved to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Visualize benchmark results")
    parser.add_argument('results', nargs='+', help='Result JSON files (can use wildcards)')
    parser.add_argument('--output-dir', default='paper', help='Output directory')
    
    args = parser.parse_args()
    
    # Expand wildcards
    result_files = []
    for pattern in args.results:
        result_files.extend(glob.glob(pattern))
    
    if not result_files:
        print("No result files found")
        return
    
    print(f"Loading {len(result_files)} result files...")
    
    # Add source path to results for tracking
    results = []
    for path in result_files:
        with open(path, 'r') as f:
            result = json.load(f)
            result['_source_path'] = path
            results.append(result)
    
    print("\nGenerating visualizations...")
    create_gantt_chart(results, args.output_dir)
    create_metrics_barplot(results, args.output_dir)
    create_leaderboard_csv(results, args.output_dir)
    
    print(f"\nAll outputs saved to {args.output_dir}/")

if __name__ == "__main__":
    main()
