"""
Sprint Management Workflows
Implements Daily Standup, Sprint Planning, Health Check, and Validation
"""

from datetime import datetime, timedelta
from typing import Dict, List, Any
from linear_client import LinearClient


class SprintWorkflows:
    """Workflows for sprint management"""

    def __init__(self, client: LinearClient, team_id: str):
        self.client = client
        self.team_id = team_id

    def daily_standup(self) -> Dict[str, Any]:
        """
        Generate daily standup report

        Returns:
            - completed: Issues completed yesterday
            - in_progress: Issues currently in progress
            - blockers: High priority or blocked issues
            - summary: Structured summary
        """
        yesterday = datetime.now() - timedelta(days=1)

        # Get all recent issues for the team
        all_issues = self.client.list_issues(
            team_id=self.team_id,
            updated_since=yesterday,
            first=100
        )

        # Categorize issues
        completed = [i for i in all_issues if i['state']['type'] == 'completed']
        in_progress = [i for i in all_issues if i['state']['type'] == 'started']
        blockers = [i for i in all_issues if i['priority'] == 1]  # Urgent priority

        # Group by assignee
        by_assignee = {}
        for issue in all_issues:
            assignee = issue.get('assignee')
            if assignee:
                name = assignee['name']
                if name not in by_assignee:
                    by_assignee[name] = {
                        'completed': [],
                        'in_progress': [],
                        'blockers': []
                    }

                if issue['state']['type'] == 'completed':
                    by_assignee[name]['completed'].append(issue)
                elif issue['state']['type'] == 'started':
                    by_assignee[name]['in_progress'].append(issue)
                if issue['priority'] == 1:
                    by_assignee[name]['blockers'].append(issue)

        return {
            'type': 'standup',
            'date': datetime.now().isoformat(),
            'completed': completed,
            'in_progress': in_progress,
            'blockers': blockers,
            'by_assignee': by_assignee,
            'stats': {
                'total_completed': len(completed),
                'total_in_progress': len(in_progress),
                'total_blockers': len(blockers),
                'team_members': len(by_assignee)
            }
        }

    def sprint_planning(self) -> Dict[str, Any]:
        """
        Generate sprint planning data

        Returns:
            - backlog: Projects in backlog
            - planned: Projects planned for next sprint
            - capacity_analysis: Team capacity insights
        """
        # Get backlog projects
        backlog = self.client.list_projects(
            team_id=self.team_id,
            state='backlog',
            first=50
        )

        # Get planned projects
        planned = self.client.list_projects(
            team_id=self.team_id,
            state='planned',
            first=50
        )

        # Get started projects (current sprint)
        started = self.client.list_projects(
            team_id=self.team_id,
            state='started',
            first=50
        )

        # Get issues for capacity analysis
        all_issues = self.client.list_issues(
            team_id=self.team_id,
            first=100
        )

        # Calculate team workload
        assignee_workload = {}
        for issue in all_issues:
            if issue['state']['type'] in ['started', 'unstarted']:
                assignee = issue.get('assignee')
                if assignee:
                    name = assignee['name']
                    assignee_workload[name] = assignee_workload.get(name, 0) + 1

        return {
            'type': 'sprint_planning',
            'date': datetime.now().isoformat(),
            'backlog': backlog,
            'planned': planned,
            'current_sprint': started,
            'capacity_analysis': {
                'assignee_workload': assignee_workload,
                'total_backlog_items': len(backlog),
                'total_planned_items': len(planned)
            }
        }

    def sprint_health_check(self) -> Dict[str, Any]:
        """
        Check current sprint health

        Returns:
            - progress: Overall progress metrics
            - at_risk: At-risk projects/issues
            - recommendations: Suggested actions
        """
        # Get active projects
        active_projects = self.client.list_projects(
            team_id=self.team_id,
            state='started',
            first=50
        )

        # Get all active issues
        active_issues = self.client.list_issues(
            team_id=self.team_id,
            state_type='started',
            first=100
        )

        # Identify at-risk items
        at_risk = []
        for project in active_projects:
            target_date = project.get('targetDate')
            if target_date:
                target = datetime.fromisoformat(target_date.replace('Z', '+00:00'))
                days_left = (target - datetime.now()).days

                progress = project.get('progress', 0)

                # At risk if less than 7 days and less than 80% complete
                if days_left < 7 and progress < 0.8:
                    at_risk.append({
                        'project': project,
                        'days_left': days_left,
                        'progress': progress,
                        'reason': f"Only {days_left} days left but only {int(progress*100)}% complete"
                    })

        # Check for overdue issues
        overdue_issues = []
        for issue in active_issues:
            due_date = issue.get('dueDate')
            if due_date:
                due = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
                if due < datetime.now():
                    overdue_issues.append(issue)

        # Calculate progress metrics
        total_issues = len(active_issues)
        completed_count = len([i for i in active_issues if i['state']['type'] == 'completed'])
        progress_percentage = (completed_count / total_issues * 100) if total_issues > 0 else 0

        return {
            'type': 'health_check',
            'date': datetime.now().isoformat(),
            'active_projects': active_projects,
            'at_risk_projects': at_risk,
            'overdue_issues': overdue_issues,
            'progress': {
                'total_issues': total_issues,
                'completed': completed_count,
                'percentage': progress_percentage
            },
            'health_status': 'at_risk' if len(at_risk) > 0 or len(overdue_issues) > 0 else 'on_track'
        }

    def project_validation(self) -> Dict[str, Any]:
        """
        Validate projects for missing data

        Returns:
            - issues: List of validation issues found
            - projects_checked: Number of projects checked
            - all_passed: Whether all validations passed
        """
        projects = self.client.list_projects(
            team_id=self.team_id,
            first=100
        )

        validation_issues = []

        for project in projects:
            # Check for missing start date
            if not project.get('startDate'):
                validation_issues.append({
                    'type': 'missing_start_date',
                    'project': project,
                    'message': f"Project '{project['name']}' is missing a start date"
                })

            # Check for missing target date
            if not project.get('targetDate'):
                validation_issues.append({
                    'type': 'missing_target_date',
                    'project': project,
                    'message': f"Project '{project['name']}' is missing a target date"
                })

            # Check for missing description
            if not project.get('description'):
                validation_issues.append({
                    'type': 'missing_description',
                    'project': project,
                    'message': f"Project '{project['name']}' is missing a description"
                })

        # Check issues for missing due dates
        active_issues = self.client.list_issues(
            team_id=self.team_id,
            state_type='started',
            first=100
        )

        for issue in active_issues:
            if not issue.get('dueDate'):
                validation_issues.append({
                    'type': 'missing_due_date',
                    'issue': issue,
                    'message': f"Issue '{issue['identifier']}' is missing a due date"
                })

        return {
            'type': 'validation',
            'date': datetime.now().isoformat(),
            'projects_checked': len(projects),
            'issues_checked': len(active_issues),
            'validation_issues': validation_issues,
            'total_issues_found': len(validation_issues),
            'all_passed': len(validation_issues) == 0
        }
