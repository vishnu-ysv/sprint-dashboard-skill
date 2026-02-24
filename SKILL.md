---
name: sprint-dashboard
description: Launch an interactive web dashboard for Linear sprint management. Shows daily standups, sprint planning, health checks, and project validation. Opens a local web UI where you can view and edit Linear data.
allowed-tools: [Bash, Read, Write]
arguments:
  - name: workflow
    description: Optional workflow to launch (standup, planning, health, validation). If not specified, shows all workflows.
    required: false
---

# Sprint Dashboard

Launch an interactive web dashboard for managing Linear sprints, standups, and project planning.

## Features

- **Daily Standup**: View yesterday's completed work, today's in-progress items, and blockers
- **Sprint Planning**: Review backlog, analyze capacity, and plan next sprint
- **Sprint Health Check**: Monitor current sprint progress and identify at-risk items
- **Project Validation**: Check for missing dates, milestones, and issues

## Usage

```bash
/sprint-dashboard
```

Or launch a specific workflow:

```bash
/sprint-dashboard standup
/sprint-dashboard planning
/sprint-dashboard health
/sprint-dashboard validation
```

## Setup

1. Set your Linear API key:
   ```bash
   export LINEAR_API_KEY="your_linear_api_key_here"
   ```

2. Optionally set your default team ID:
   ```bash
   export LINEAR_TEAM_ID="your_team_id"
   ```

3. Run the skill:
   ```bash
   /sprint-dashboard
   ```

The dashboard will open automatically in your browser at http://localhost:8080

## Requirements

- Python 3.10+
- Linear API key
- Internet connection

## Configuration

Create a `.env` file in the skill directory with:

```
LINEAR_API_KEY=lin_api_xxx
LINEAR_TEAM_ID=your-team-id
```
