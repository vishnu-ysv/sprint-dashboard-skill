# Sprint Dashboard Skill

An interactive web dashboard for managing Linear sprints, standups, and project planning. Built as a Claude Code skill.

## Features

- **📊 Daily Standup**: View yesterday's completed work, today's in-progress items, and blockers
- **📋 Sprint Planning**: Review backlog, analyze team capacity, and plan next sprint
- **💚 Sprint Health Check**: Monitor current sprint progress and identify at-risk items
- **✅ Project Validation**: Check for missing dates, milestones, and issues

## Quick Start

### Prerequisites

- Python 3.10 or higher
- Linear API key ([Get one here](https://linear.app/settings/api))
- Linear Team ID

### Installation

1. Clone this repository:
```bash
git clone https://github.com/YOUR_USERNAME/sprint-dashboard-skill.git
cd sprint-dashboard-skill
```

2. Install Python dependencies:
```bash
cd scripts
pip install -r requirements.txt
```

3. Create a `.env` file in the root directory:
```bash
LINEAR_API_KEY=your_linear_api_key_here
LINEAR_TEAM_ID=your_team_id_here
```

### Running the Dashboard

```bash
cd scripts
python dashboard_server.py
```

The dashboard will automatically open in your browser at http://localhost:8080

## Installation as Claude Code Skill

To use this as a Claude Code skill:

1. Copy the entire directory to your Claude skills folder:
```bash
cp -r . ~/.claude/skills/sprint-dashboard/
```

2. In Claude Code, run:
```bash
/sprint-dashboard
```

The dashboard will launch automatically.

## Usage

### Workflows

Click any of the workflow buttons to view different aspects of your sprint:

1. **Daily Standup** - Shows team progress from yesterday and today
2. **Sprint Planning** - Helps plan upcoming sprints
3. **Health Check** - Monitors sprint health and identifies risks
4. **Validation** - Checks for data quality issues

### API Endpoints

The dashboard provides REST API endpoints:

- `GET /api/workflows/standup` - Daily standup data
- `GET /api/workflows/planning` - Sprint planning data
- `GET /api/workflows/health` - Health check data
- `GET /api/workflows/validation` - Validation results
- `GET /api/issues` - List issues
- `PUT /api/issues/:id` - Update issue
- `POST /api/issues/:id/comments` - Add comment
- `GET /api/projects` - List projects

## Configuration

### Environment Variables

- `LINEAR_API_KEY` (required) - Your Linear API key
- `LINEAR_TEAM_ID` (required) - Your Linear team ID
- `PORT` (optional) - Server port (default: 8080)

### Finding Your Team ID

1. Go to Linear Settings
2. Navigate to your team
3. Copy the team ID from the URL or API

## Architecture

```
sprint-dashboard-skill/
├── SKILL.md                 # Skill definition for Claude Code
├── scripts/
│   ├── dashboard_server.py  # Flask web server
│   ├── linear_client.py     # Linear API wrapper
│   ├── workflows.py         # Workflow implementations
│   └── requirements.txt     # Python dependencies
├── web/
│   ├── index.html          # Dashboard UI
│   ├── app.js              # JavaScript application
│   └── styles.css          # Styling
└── README.md
```

## Development

### Adding New Workflows

1. Add workflow method to `scripts/workflows.py`:
```python
def my_workflow(self) -> Dict[str, Any]:
    # Implementation
    return {'type': 'my_workflow', ...}
```

2. Add API endpoint to `scripts/dashboard_server.py`:
```python
@app.route('/api/workflows/my-workflow')
def workflow_my_workflow():
    return jsonify(workflows.my_workflow())
```

3. Add rendering function to `web/app.js`:
```javascript
function renderMyWorkflow(data) {
    // Render UI
}
```

### Running Tests

```bash
cd scripts
python -m pytest tests/
```

## Troubleshooting

### "Linear client not initialized"

Make sure `LINEAR_API_KEY` is set in your environment:
```bash
export LINEAR_API_KEY="your_key_here"
```

### "Workflows not initialized"

Set your `LINEAR_TEAM_ID`:
```bash
export LINEAR_TEAM_ID="your_team_id"
```

### Port already in use

Change the port:
```bash
PORT=8081 python dashboard_server.py
```

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Credits

Built with:
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [Linear API](https://developers.linear.app/) - Issue tracking
- Claude Code - AI-powered development

## Support

For issues and questions:
- Open an issue on GitHub
- Check the [Linear API docs](https://developers.linear.app/)
- Review the [Claude Code documentation](https://code.claude.com/)
