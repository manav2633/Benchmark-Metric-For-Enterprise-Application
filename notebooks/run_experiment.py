# %% [markdown]
# # Enterprise MAS Bench - Experiment Runner
# This notebook demonstrates how to run a benchmark experiment.

# %% Cell 1: Install dependencies
# !pip install -r ../requirements.txt

# %% Cell 2: Load scenario JSON
import json
from src.scenario import Scenario

scenario = Scenario.load('../experiments/examples/p3_logistics.json')
print(f"Loaded scenario: {scenario.name}")
print(f"Agents: {[a.name for a in scenario.agents]}")
print(f"Max steps: {scenario.max_steps}")

# %% Cell 3: Instantiate Coordinator and register agents
from src.coordinator import Coordinator

seed = 42
coordinator = Coordinator(scenario, seed=seed)
print(f"Registered agents: {list(coordinator.agents.keys())}")

# %% Cell 4: Run experiment
history = coordinator.run(mode="synchronous")
print(f"\nExperiment completed in {len(history)} steps")

# %% Cell 5: Save results
import os
from datetime import datetime

os.makedirs('../results', exist_ok=True)
result_data = {
    "scenario_id": scenario.id,
    "seed": seed,
    "steps_completed": len(history),
    "history": history
}

output_path = '../results/sample_run.json'
with open(output_path, 'w') as f:
    json.dump(result_data, f, indent=2, default=str)

print(f"Results saved to {output_path}")

# %% Cell 6: Run evaluator and display metrics
from src.evaluator import Evaluator

evaluator = Evaluator()
scenario_dict = json.loads(open('../experiments/examples/p3_logistics.json').read())
metrics = evaluator.evaluate_run(result_data, scenario_dict)

print("\n=== Evaluation Metrics ===")
for key, value in metrics.items():
    print(f"{key}: {value}")

# %% Cell 7: Plot Gantt chart for logistics scenario
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from datetime import datetime, timedelta

# Extract agent activity from history
fig, ax = plt.subplots(figsize=(12, 6))

agents = list(coordinator.agents.keys())
colors = {'Coordinator': 'skyblue', 'Driver': 'lightgreen'}

for agent_idx, agent_name in enumerate(agents):
    for step_idx, step_data in enumerate(history):
        results = step_data.get('results', {})
        if agent_name in results:
            action = results[agent_name]
            # Draw a bar for this step
            ax.barh(agent_idx, 1, left=step_idx, 
                   color=colors.get(agent_name, 'gray'),
                   edgecolor='black', linewidth=0.5)
            
            # Add action label
            action_text = action.get('action', 'unknown')
            ax.text(step_idx + 0.5, agent_idx, action_text[:8], 
                   ha='center', va='center', fontsize=8)

ax.set_yticks(range(len(agents)))
ax.set_yticklabels(agents)
ax.set_xlabel('Step')
ax.set_ylabel('Agent')
ax.set_title('Agent Activity Gantt Chart - Logistics Scenario')
ax.grid(True, axis='x', alpha=0.3)

plt.tight_layout()
plt.savefig('../results/gantt_chart.png', dpi=150)
plt.show()

print("\nGantt chart saved to results/gantt_chart.png")
