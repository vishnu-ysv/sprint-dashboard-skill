"""
Flask Web Server for Sprint Dashboard
Serves the dashboard UI and provides API endpoints
"""

import os
import sys
import webbrowser
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from linear_client import LinearClient
from workflows import SprintWorkflows
import threading
import time

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='../web', static_url_path='')
CORS(app)

# Initialize Linear client
try:
    linear_client = LinearClient()
    team_id = os.getenv('LINEAR_TEAM_ID')
    workflows = SprintWorkflows(linear_client, team_id) if team_id else None
except Exception as e:
    print(f"Warning: Could not initialize Linear client: {e}")
    linear_client = None
    workflows = None


@app.route('/')
def index():
    """Serve the main dashboard page"""
    return send_from_directory('../web', 'index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'linear_connected': linear_client is not None,
        'team_id': os.getenv('LINEAR_TEAM_ID')
    })


@app.route('/api/teams', methods=['GET'])
def get_teams():
    """Get list of teams"""
    if not linear_client:
        return jsonify({'error': 'Linear client not initialized'}), 500

    try:
        teams = linear_client.list_teams()
        return jsonify(teams)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/viewer', methods=['GET'])
def get_viewer():
    """Get current user information"""
    if not linear_client:
        return jsonify({'error': 'Linear client not initialized'}), 500

    try:
        viewer = linear_client.get_viewer()
        return jsonify(viewer)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/workflows/standup', methods=['GET'])
def workflow_standup():
    """Run daily standup workflow"""
    if not workflows:
        return jsonify({'error': 'Workflows not initialized. Set LINEAR_TEAM_ID'}), 500

    try:
        result = workflows.daily_standup()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/workflows/planning', methods=['GET'])
def workflow_planning():
    """Run sprint planning workflow"""
    if not workflows:
        return jsonify({'error': 'Workflows not initialized. Set LINEAR_TEAM_ID'}), 500

    try:
        result = workflows.sprint_planning()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/workflows/health', methods=['GET'])
def workflow_health():
    """Run sprint health check workflow"""
    if not workflows:
        return jsonify({'error': 'Workflows not initialized. Set LINEAR_TEAM_ID'}), 500

    try:
        result = workflows.sprint_health_check()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/workflows/validation', methods=['GET'])
def workflow_validation():
    """Run project validation workflow"""
    if not workflows:
        return jsonify({'error': 'Workflows not initialized. Set LINEAR_TEAM_ID'}), 500

    try:
        result = workflows.project_validation()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/issues', methods=['GET'])
def get_issues():
    """Get issues with optional filters"""
    if not linear_client:
        return jsonify({'error': 'Linear client not initialized'}), 500

    try:
        team_id = request.args.get('team_id') or os.getenv('LINEAR_TEAM_ID')
        state_type = request.args.get('state_type')
        assignee_id = request.args.get('assignee_id')

        issues = linear_client.list_issues(
            team_id=team_id,
            state_type=state_type,
            assignee_id=assignee_id,
            first=100
        )
        return jsonify(issues)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/issues/<issue_id>', methods=['PUT'])
def update_issue(issue_id):
    """Update an issue"""
    if not linear_client:
        return jsonify({'error': 'Linear client not initialized'}), 500

    try:
        data = request.json
        result = linear_client.update_issue(
            issue_id=issue_id,
            title=data.get('title'),
            description=data.get('description'),
            state_id=data.get('state_id'),
            assignee_id=data.get('assignee_id'),
            due_date=data.get('due_date'),
            priority=data.get('priority')
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/issues/<issue_id>/comments', methods=['POST'])
def create_comment(issue_id):
    """Create a comment on an issue"""
    if not linear_client:
        return jsonify({'error': 'Linear client not initialized'}), 500

    try:
        data = request.json
        body = data.get('body')
        if not body:
            return jsonify({'error': 'Comment body is required'}), 400

        result = linear_client.create_comment(issue_id=issue_id, body=body)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get projects with optional filters"""
    if not linear_client:
        return jsonify({'error': 'Linear client not initialized'}), 500

    try:
        team_id = request.args.get('team_id') or os.getenv('LINEAR_TEAM_ID')
        state = request.args.get('state')

        projects = linear_client.list_projects(
            team_id=team_id,
            state=state,
            first=50
        )
        return jsonify(projects)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


def open_browser():
    """Open browser after short delay"""
    time.sleep(1.5)  # Wait for server to start
    webbrowser.open('http://localhost:8080')


def main():
    """Main entry point"""
    # Check if Linear API key is set
    if not os.getenv('LINEAR_API_KEY'):
        print("Error: LINEAR_API_KEY environment variable is not set")
        print("Please set it with: export LINEAR_API_KEY='your_key_here'")
        sys.exit(1)

    # Check if team ID is set
    if not os.getenv('LINEAR_TEAM_ID'):
        print("Warning: LINEAR_TEAM_ID is not set. Some workflows may not work.")
        print("Set it with: export LINEAR_TEAM_ID='your_team_id'")

    # Open browser in background thread
    threading.Thread(target=open_browser, daemon=True).start()

    # Start server
    print("Starting Sprint Dashboard server...")
    print("Dashboard will open at http://localhost:8080")
    app.run(host='0.0.0.0', port=8080, debug=False)


if __name__ == '__main__':
    main()
