"""
Linear API Client Wrapper
Provides simplified access to Linear's GraphQL API
"""

import os
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta


class LinearClient:
    """Client for interacting with Linear's GraphQL API"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('LINEAR_API_KEY')
        if not self.api_key:
            raise ValueError("LINEAR_API_KEY must be provided or set in environment")

        self.base_url = "https://api.linear.app/graphql"
        self.headers = {
            "Authorization": f"{self.api_key}",
            "Content-Type": "application/json"
        }

    def _query(self, query: str, variables: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute a GraphQL query"""
        payload = {"query": query}
        if variables:
            payload["variables"] = variables

        response = requests.post(
            self.base_url,
            json=payload,
            headers=self.headers
        )
        response.raise_for_status()
        data = response.json()

        if "errors" in data:
            raise Exception(f"GraphQL errors: {data['errors']}")

        return data.get("data", {})

    def get_viewer(self) -> Dict[str, Any]:
        """Get current user information"""
        query = """
        query {
            viewer {
                id
                name
                email
            }
        }
        """
        return self._query(query).get("viewer", {})

    def list_teams(self) -> List[Dict[str, Any]]:
        """List all teams"""
        query = """
        query {
            teams {
                nodes {
                    id
                    name
                    key
                }
            }
        }
        """
        return self._query(query).get("teams", {}).get("nodes", [])

    def list_issues(
        self,
        team_id: Optional[str] = None,
        assignee_id: Optional[str] = None,
        state_type: Optional[str] = None,
        updated_since: Optional[datetime] = None,
        first: int = 50
    ) -> List[Dict[str, Any]]:
        """
        List issues with filters

        Args:
            team_id: Filter by team ID
            assignee_id: Filter by assignee ID
            state_type: Filter by state type (backlog, unstarted, started, completed, canceled)
            updated_since: Filter by updated date
            first: Number of results to return
        """
        filters = []
        if team_id:
            filters.append(f'team: {{id: {{eq: "{team_id}"}}}}')
        if assignee_id:
            filters.append(f'assignee: {{id: {{eq: "{assignee_id}"}}}}')
        if state_type:
            filters.append(f'state: {{type: {{eq: "{state_type}"}}}}')
        if updated_since:
            iso_date = updated_since.isoformat()
            filters.append(f'updatedAt: {{gte: "{iso_date}"}}')

        filter_str = ", ".join(filters)
        filter_clause = f"filter: {{{filter_str}}}" if filters else ""

        query = f"""
        query {{
            issues({filter_clause}, first: {first}) {{
                nodes {{
                    id
                    identifier
                    title
                    description
                    priority
                    priorityLabel
                    dueDate
                    createdAt
                    updatedAt
                    completedAt
                    state {{
                        id
                        name
                        type
                        color
                    }}
                    assignee {{
                        id
                        name
                        email
                    }}
                    team {{
                        id
                        name
                        key
                    }}
                    project {{
                        id
                        name
                    }}
                }}
            }}
        }}
        """
        return self._query(query).get("issues", {}).get("nodes", [])

    def list_projects(
        self,
        team_id: Optional[str] = None,
        state: Optional[str] = None,
        first: int = 50
    ) -> List[Dict[str, Any]]:
        """
        List projects

        Args:
            team_id: Filter by team ID
            state: Filter by state (backlog, planned, started, paused, completed, canceled)
            first: Number of results
        """
        filters = []
        if team_id:
            filters.append(f'team: {{id: {{eq: "{team_id}"}}}}')
        if state:
            filters.append(f'state: {{eq: "{state}"}}')

        filter_str = ", ".join(filters)
        filter_clause = f"filter: {{{filter_str}}}" if filters else ""

        query = f"""
        query {{
            projects({filter_clause}, first: {first}) {{
                nodes {{
                    id
                    name
                    description
                    state
                    startDate
                    targetDate
                    progress
                    lead {{
                        id
                        name
                    }}
                    team {{
                        id
                        name
                    }}
                }}
            }}
        }}
        """
        return self._query(query).get("projects", {}).get("nodes", [])

    def update_issue(
        self,
        issue_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        state_id: Optional[str] = None,
        assignee_id: Optional[str] = None,
        due_date: Optional[str] = None,
        priority: Optional[int] = None
    ) -> Dict[str, Any]:
        """Update an issue"""
        updates = []
        if title:
            updates.append(f'title: "{title}"')
        if description:
            updates.append(f'description: "{description}"')
        if state_id:
            updates.append(f'stateId: "{state_id}"')
        if assignee_id:
            updates.append(f'assigneeId: "{assignee_id}"')
        if due_date:
            updates.append(f'dueDate: "{due_date}"')
        if priority is not None:
            updates.append(f'priority: {priority}')

        update_str = ", ".join(updates)

        query = f"""
        mutation {{
            issueUpdate(id: "{issue_id}", input: {{{update_str}}}) {{
                success
                issue {{
                    id
                    title
                    updatedAt
                }}
            }}
        }}
        """
        return self._query(query).get("issueUpdate", {})

    def create_comment(
        self,
        issue_id: str,
        body: str
    ) -> Dict[str, Any]:
        """Create a comment on an issue"""
        query = f"""
        mutation {{
            commentCreate(input: {{issueId: "{issue_id}", body: "{body}"}}) {{
                success
                comment {{
                    id
                    body
                    createdAt
                }}
            }}
        }}
        """
        return self._query(query).get("commentCreate", {})

    def get_issue(self, issue_id: str) -> Dict[str, Any]:
        """Get detailed issue information"""
        query = f"""
        query {{
            issue(id: "{issue_id}") {{
                id
                identifier
                title
                description
                priority
                priorityLabel
                dueDate
                state {{
                    id
                    name
                    type
                }}
                assignee {{
                    id
                    name
                    email
                }}
                team {{
                    id
                    name
                }}
                project {{
                    id
                    name
                }}
                comments {{
                    nodes {{
                        id
                        body
                        user {{
                            name
                        }}
                        createdAt
                    }}
                }}
            }}
        }}
        """
        return self._query(query).get("issue", {})
