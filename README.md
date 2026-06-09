# Davao DC Bus Simulator

A simple bus route simulation for Davao City, implemented in Python using Pygame.

## Overview

This repository contains a single simulator script that models bus operations for Davao City routes R102 and R103.
The simulation tracks passenger flow, boarding and alighting behavior, average wait times, queue growth, and vehicle occupancy.

## Features

- Simulates only PM shift bus routes for Davao City
- Visual display of buses, stops, and passenger events
- Route-specific passenger arrival and alighting patterns
- In-game statistics and event logging
- Adjustable simulation speed and demand level

## Controls

- `SPACE` — Start / Pause simulation
- `R` — Reset simulation
- `S` — Toggle statistics display
- `1`–`4` — Change simulation speed
- Mouse click — Interact with UI buttons

## Requirements

- Python 3.8+ (or newer)
- `pygame`

Install dependencies with:

```bash
python -m pip install pygame
```

## Running the Simulator

From the repository root, run:

```bash
python "dc_bus_simulator (1).py"
```

> Note: The script file name contains spaces and parentheses, so quote the path when running it from the command line.

## Notes

- The current script version is `DC Bus Simulator v2.1`.
- The simulator is configured for a bus capacity of 95 and multiple predefined Davao City stops.
- The repository contains the main simulator file and a Python bytecode cache folder.
