#!/usr/bin/env python3
"""Visualize model usage data with requests and users breakdown"""

import json
import sys
import argparse
import matplotlib.pyplot as plt
import numpy as np

def load_input():
    """Load data from file argument or stdin pipe"""
    parser = argparse.ArgumentParser(description="Visualize model usage data")
    parser.add_argument("input_file", nargs="?", help="JSON file with model data (optional, reads from stdin if not provided)")
    parser.add_argument("-o", "--output", default="model_analytics.png", help="Output file for the visualization")
    
    args = parser.parse_args()
    
    # Read from file or stdin
    if args.input_file:
        with open(args.input_file, "r") as f:
            raw_data = json.load(f)
    else:
        # Check if data is piped in
        if not sys.stdin.isatty():
            raw_data = json.load(sys.stdin)
        else:
            print("Error: No input provided. Usage: python visualize_models.py <file> or cat data.json | python visualize_models.py")
            sys.exit(1)
    
    # Handle both direct dict and list with dict
    if isinstance(raw_data, list) and len(raw_data) > 0:
        if "model_breakdown" in raw_data[0]:
            data = raw_data[0]["model_breakdown"]
        else:
            data = raw_data[0]
    elif isinstance(raw_data, dict):
        if "model_breakdown" in raw_data:
            data = raw_data["model_breakdown"]
        else:
            data = raw_data
    else:
        raise ValueError("Invalid data format")
    
    return data, args.output

# Load data from input
data, output_file = load_input()

# Extract model names, requests, and users
models = list(data.keys())
requests = [data[m]["requests"] for m in models]
users = [data[m]["users"] for m in models]

# Create figure with subplots
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Model Usage Analytics", fontsize=16, fontweight="bold")

# 1. Requests by Model (Bar Chart)
ax1 = axes[0, 0]
colors_requests = plt.cm.Blues(np.linspace(0.4, 0.8, len(models)))
bars1 = ax1.bar(range(len(models)), requests, color=colors_requests)
ax1.set_xticks(range(len(models)))
ax1.set_xticklabels(models, rotation=45, ha="right", fontsize=9)
ax1.set_ylabel("Number of Requests", fontsize=10)
ax1.set_title("Requests by Model", fontweight="bold")
ax1.grid(axis="y", alpha=0.3)

# Add value labels on bars
for bar in bars1:
    height = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(height)}', ha='center', va='bottom', fontsize=8)

# 2. Users by Model (Bar Chart)
ax2 = axes[0, 1]
colors_users = plt.cm.Greens(np.linspace(0.4, 0.8, len(models)))
bars2 = ax2.bar(range(len(models)), users, color=colors_users)
ax2.set_xticks(range(len(models)))
ax2.set_xticklabels(models, rotation=45, ha="right", fontsize=9)
ax2.set_ylabel("Number of Users", fontsize=10)
ax2.set_title("Users by Model", fontweight="bold")
ax2.grid(axis="y", alpha=0.3)

# Add value labels on bars
for bar in bars2:
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., height,
            f'{int(height)}', ha='center', va='bottom', fontsize=8)

# 3. Pie Chart - Requests Distribution
ax3 = axes[1, 0]
# Filter out models with 0 requests for cleaner pie chart
models_with_requests = [m for m in models if data[m]["requests"] > 0]
requests_filtered = [data[m]["requests"] for m in models_with_requests]
colors_pie = plt.cm.Set3(np.linspace(0, 1, len(models_with_requests)))
wedges, texts, autotexts = ax3.pie(requests_filtered, labels=models_with_requests, autopct="%1.1f%%",
                                     colors=colors_pie, startangle=90)
ax3.set_title("Requests Distribution", fontweight="bold")
for text in texts:
    text.set_fontsize(8)
for autotext in autotexts:
    autotext.set_fontsize(7)
    autotext.set_color("white")
    autotext.set_fontweight("bold")

# 4. Summary Statistics Table
ax4 = axes[1, 1]
ax4.axis("off")

total_requests = sum(requests)
total_users = sum(users)
avg_requests_per_model = total_requests / len(models)
avg_users_per_model = total_users / len(models)
max_requests_model = models[requests.index(max(requests))]
max_users_model = models[users.index(max(users))]

summary_text = f"""
SUMMARY STATISTICS

Total Requests: {total_requests}
Total Users: {total_users}
Number of Models: {len(models)}

Average Requests per Model: {avg_requests_per_model:.1f}
Average Users per Model: {avg_users_per_model:.1f}

Top Model (Requests): {max_requests_model}
  Requests: {max(requests)}, Users: {data[max_requests_model]['users']}

Top Model (Users): {max_users_model}
  Requests: {data[max_users_model]['requests']}, Users: {max(users)}
"""

ax4.text(0.1, 0.5, summary_text, fontsize=10, family="monospace",
         verticalalignment="center", bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.5))

plt.tight_layout()
plt.savefig(output_file, dpi=300, bbox_inches="tight")
print(f"✓ Visualization saved as '{output_file}'")
