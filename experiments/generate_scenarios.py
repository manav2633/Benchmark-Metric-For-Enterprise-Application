"""
Scenario Generator - Create parametric variations of benchmark scenarios

Usage:
    python experiments/generate_scenarios.py --scenario p3 --n 50 --agents_min 1 --agents_max 50
    python experiments/generate_scenarios.py --scenario p1 --n 100 --tasks_max 500
"""

import argparse
import json
import os
import random
from typing import Dict, Any, List

# Fixed seeds for reproducibility
SEEDS = [42, 101, 2025]

# Template definitions
TEMPLATES = {
    "p1": {
        "id": "p1_procurement",
        "name": "Procurement Negotiation",
        "description": "Agents negotiate purchase agreements",
        "agent_template": {
            "role": "Procurement Officer",
            "goal": "Optimize procurement terms",
            "framework": "custom",
            "tools": ["calculator", "contract_editor"]
        },
        "task_template": {
            "description": "Negotiate item {item_id}",
            "dependencies": []
        }
    },
    "p2": {
        "id": "p2_ticket",
        "name": "IT Ticket Resolution",
        "description": "Resolve user technical issues",
        "agent_template": {
            "role": "IT Support",
            "goal": "Resolve tickets efficiently",
            "framework": "langgraph",
            "tools": ["knowledge_base", "ticket_system"]
        },
        "task_template": {
            "description": "Handle ticket {item_id}",
            "dependencies": []
        }
    },
    "p3": {
        "id": "p3_logistics",
        "name": "Supply Chain Logistics",
        "description": "Coordinate delivery across multiple hubs",
        "agent_template": {
            "role": "Logistics Coordinator",
            "goal": "Optimize delivery routes",
            "framework": "crewai",
            "tools": ["route_optimizer", "tracking_system"]
        },
        "task_template": {
            "description": "Route shipment {item_id}",
            "dependencies": []
        }
    }
}

def generate_scenario(template_id: str, n_agents: int, n_tasks: int, 
                     disruption_rate: float, seed: int) -> Dict[str, Any]:
    """Generate a scenario instance."""
    random.seed(seed)
    
    template = TEMPLATES[template_id]
    
    # Generate agents
    agents = []
    for i in range(n_agents):
        agent = template["agent_template"].copy()
        agent["name"] = f"Agent_{i+1}"
        agents.append(agent)
    
    # Generate tasks
    tasks = []
    for i in range(n_tasks):
        task = {
            "id": f"task_{i+1}",
            "description": template["task_template"]["description"].format(item_id=i+1),
            "assigned_to": agents[random.randint(0, n_agents-1)]["name"] if n_agents > 0 else None,
            "dependencies": []
        }
        
        # Add some random dependencies (20% chance)
        if i > 0 and random.random() < 0.2:
            num_deps = random.randint(1, min(3, i))
            task["dependencies"] = [f"task_{random.randint(1, i)}" for _ in range(num_deps)]
        
        tasks.append(task)
    
    # Generate disruptions
    disruptions = []
    if disruption_rate > 0:
        num_disruptions = max(1, int(disruption_rate * n_tasks))
        disruption_types = ["vendor_delay", "vehicle_breakdown", "missing_logs", "agent_unresponsive"]
        
        for _ in range(num_disruptions):
            disruption = {
                "type": random.choice(disruption_types),
                "probability": random.uniform(0.05, 0.3),
                "params": {"duration": random.randint(1, 5)}
            }
            if random.random() < 0.5 and n_agents > 0:
                disruption["target_agent"] = agents[random.randint(0, n_agents-1)]["name"]
            disruptions.append(disruption)
    
    # Build scenario
    scenario = {
        "id": f"{template['id']}_n{n_agents}_t{n_tasks}_d{int(disruption_rate*100)}_s{seed}",
        "name": template["name"],
        "description": template["description"],
        "agents": agents,
        "tasks": tasks,
        "constraints": [
            f"Complete within {min(100, n_tasks * 2)} steps",
            "Maintain coordination efficiency > 0.8"
        ],
        "disruptions": disruptions,
        "metadata": {
            "generated": True,
            "seed": seed,
            "n_agents": n_agents,
            "n_tasks": n_tasks,
            "disruption_rate": disruption_rate,
            "template": template_id
        },
        "max_steps": min(100, n_tasks * 2)
    }
    
    return scenario

def main():
    parser = argparse.ArgumentParser(description="Generate benchmark scenario instances")
    parser.add_argument("--scenario", required=True, choices=["p1", "p2", "p3"],
                       help="Scenario template")
    parser.add_argument("--n", type=int, default=10,
                       help="Number of instances to generate")
    parser.add_argument("--agents_min", type=int, default=1,
                       help="Minimum number of agents")
    parser.add_argument("--agents_max", type=int, default=10,
                       help="Maximum number of agents")
    parser.add_argument("--tasks_min", type=int, default=1,
                       help="Minimum number of tasks")
    parser.add_argument("--tasks_max", type=int, default=50,
                       help="Maximum number of tasks")
    parser.add_argument("--disruption_min", type=float, default=0.0,
                       help="Minimum disruption rate (0.0-1.0)")
    parser.add_argument("--disruption_max", type=float, default=0.3,
                       help="Maximum disruption rate (0.0-1.0)")
    parser.add_argument("--output_dir", default="experiments/generated",
                       help="Output directory")
    
    args = parser.parse_args()
    
    os.makedirs(args.output_dir, exist_ok=True)
    
    print(f"Generating {args.n} instances of {args.scenario}...")
    
    generated = 0
    for i in range(args.n):
        # Use different seeds for different instances
        seed = SEEDS[i % len(SEEDS)] + i
        
        # Random parameter selection
        random.seed(seed)
        n_agents = random.randint(args.agents_min, args.agents_max)
        n_tasks = random.randint(args.tasks_min, args.tasks_max)
        disruption_rate = random.uniform(args.disruption_min, args.disruption_max)
        
        # Generate scenario
        scenario = generate_scenario(args.scenario, n_agents, n_tasks, disruption_rate, seed)
        
        # Save to file
        filename = f"{args.scenario}_seed_{seed}.json"
        output_path = os.path.join(args.output_dir, filename)
        
        with open(output_path, 'w') as f:
            json.dump(scenario, f, indent=2)
        
        generated += 1
        if (i + 1) % 10 == 0:
            print(f"  Generated {i + 1}/{args.n}...")
    
    print(f"\n✓ Generated {generated} scenarios to {args.output_dir}/")
    print(f"  Parameter ranges:")
    print(f"    Agents: {args.agents_min}-{args.agents_max}")
    print(f"    Tasks: {args.tasks_min}-{args.tasks_max}")
    print(f"    Disruption: {args.disruption_min:.2f}-{args.disruption_max:.2f}")

if __name__ == "__main__":
    main()
