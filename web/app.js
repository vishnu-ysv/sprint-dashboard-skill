// Sprint Dashboard JavaScript

const API_URL = 'http://localhost:8080/api';
let currentWorkflow = null;

// Initialize app
async function init() {
    await loadUserInfo();
    setupEventListeners();
}

// Setup event listeners
function setupEventListeners() {
    // Workflow buttons
    document.querySelectorAll('.workflow-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const workflow = btn.dataset.workflow;
            loadWorkflow(workflow);
        });
    });

    // Modal close
    const modal = document.getElementById('modal');
    const closeBtn = document.querySelector('.close');
    closeBtn.addEventListener('click', () => {
        modal.classList.add('hidden');
    });

    // Close modal on outside click
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.add('hidden');
        }
    });
}

// Load user info
async function loadUserInfo() {
    try {
        const response = await fetch(`${API_URL}/viewer`);
        const user = await response.json();

        if (user.error) {
            document.getElementById('userInfo').innerHTML = `
                <span style="color: #e53e3e;">⚠️ ${user.error}</span>
            `;
            return;
        }

        document.getElementById('userInfo').innerHTML = `
            <span>👤 ${user.name}</span>
        `;
    } catch (error) {
        console.error('Error loading user info:', error);
    }
}

// Load workflow
async function loadWorkflow(workflow) {
    currentWorkflow = workflow;

    // Update active button
    document.querySelectorAll('.workflow-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.workflow === workflow) {
            btn.classList.add('active');
        }
    });

    // Show loading
    const content = document.getElementById('content');
    content.innerHTML = '<div class="loading">Loading...</div>';

    try {
        const response = await fetch(`${API_URL}/workflows/${workflow}`);
        const data = await response.json();

        if (data.error) {
            showError(data.error);
            return;
        }

        // Render workflow
        switch (workflow) {
            case 'standup':
                renderStandup(data);
                break;
            case 'planning':
                renderPlanning(data);
                break;
            case 'health':
                renderHealth(data);
                break;
            case 'validation':
                renderValidation(data);
                break;
        }
    } catch (error) {
        showError(`Failed to load workflow: ${error.message}`);
    }
}

// Render daily standup
function renderStandup(data) {
    const content = document.getElementById('content');
    const date = new Date(data.date).toLocaleDateString();

    let html = `
        <div class="workflow-header">
            <h2>📊 Daily Standup</h2>
            <div class="date">${date}</div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>Completed Yesterday</h3>
                <div class="value">${data.stats.total_completed}</div>
            </div>
            <div class="stat-card">
                <h3>In Progress</h3>
                <div class="value">${data.stats.total_in_progress}</div>
            </div>
            <div class="stat-card">
                <h3>Blockers</h3>
                <div class="value">${data.stats.total_blockers}</div>
            </div>
            <div class="stat-card">
                <h3>Team Members</h3>
                <div class="value">${data.stats.team_members}</div>
            </div>
        </div>
    `;

    // By assignee
    for (const [name, issues] of Object.entries(data.by_assignee)) {
        html += `
            <div class="assignee-section">
                <h4>👤 ${name}</h4>
                ${renderIssueSection('Completed', issues.completed)}
                ${renderIssueSection('In Progress', issues.in_progress)}
                ${issues.blockers.length > 0 ? renderIssueSection('Blockers', issues.blockers) : ''}
            </div>
        `;
    }

    content.innerHTML = html;
}

// Render planning
function renderPlanning(data) {
    const content = document.getElementById('content');
    const date = new Date(data.date).toLocaleDateString();

    let html = `
        <div class="workflow-header">
            <h2>📋 Sprint Planning</h2>
            <div class="date">${date}</div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>Backlog Items</h3>
                <div class="value">${data.capacity_analysis.total_backlog_items}</div>
            </div>
            <div class="stat-card">
                <h3>Planned Items</h3>
                <div class="value">${data.capacity_analysis.total_planned_items}</div>
            </div>
            <div class="stat-card">
                <h3>Current Sprint</h3>
                <div class="value">${data.current_sprint.length}</div>
            </div>
        </div>
    `;

    // Workload by assignee
    html += `
        <div class="section">
            <h3>Team Workload</h3>
            <div class="stats-grid">
    `;
    for (const [name, count] of Object.entries(data.capacity_analysis.assignee_workload)) {
        html += `
            <div class="stat-card">
                <h3>${name}</h3>
                <div class="value">${count}</div>
            </div>
        `;
    }
    html += '</div></div>';

    // Projects
    html += renderProjectSection('Current Sprint', data.current_sprint);
    html += renderProjectSection('Backlog', data.backlog);
    html += renderProjectSection('Planned', data.planned);

    content.innerHTML = html;
}

// Render health check
function renderHealth(data) {
    const content = document.getElementById('content');
    const date = new Date(data.date).toLocaleDateString();

    let html = `
        <div class="workflow-header">
            <h2>💚 Sprint Health Check</h2>
            <div class="date">${date}</div>
            <div style="margin-top: 10px;">
                <span class="health-status ${data.health_status}">${data.health_status.replace('_', ' ').toUpperCase()}</span>
            </div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>Total Issues</h3>
                <div class="value">${data.progress.total_issues}</div>
            </div>
            <div class="stat-card">
                <h3>Completed</h3>
                <div class="value">${data.progress.completed}</div>
            </div>
            <div class="stat-card">
                <h3>Progress</h3>
                <div class="value">${Math.round(data.progress.percentage)}%</div>
            </div>
            <div class="stat-card">
                <h3>At Risk</h3>
                <div class="value">${data.at_risk_projects.length}</div>
            </div>
        </div>
    `;

    // At-risk projects
    if (data.at_risk_projects.length > 0) {
        html += `
            <div class="section">
                <h3>⚠️ At-Risk Projects</h3>
        `;
        data.at_risk_projects.forEach(item => {
            html += `
                <div class="validation-issue warning">
                    <h4>${item.project.name}</h4>
                    <p>${item.reason}</p>
                    <div class="progress-bar">
                        <div class="progress-fill" style="width: ${item.progress * 100}%"></div>
                    </div>
                </div>
            `;
        });
        html += '</div>';
    }

    // Overdue issues
    if (data.overdue_issues.length > 0) {
        html += `
            <div class="section">
                <h3>🔴 Overdue Issues</h3>
                ${renderIssueTable(data.overdue_issues)}
            </div>
        `;
    }

    // Active projects
    html += renderProjectSection('Active Projects', data.active_projects);

    content.innerHTML = html;
}

// Render validation
function renderValidation(data) {
    const content = document.getElementById('content');
    const date = new Date(data.date).toLocaleDateString();

    let html = `
        <div class="workflow-header">
            <h2>✅ Project Validation</h2>
            <div class="date">${date}</div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <h3>Projects Checked</h3>
                <div class="value">${data.projects_checked}</div>
            </div>
            <div class="stat-card">
                <h3>Issues Checked</h3>
                <div class="value">${data.issues_checked}</div>
            </div>
            <div class="stat-card">
                <h3>Issues Found</h3>
                <div class="value">${data.total_issues_found}</div>
            </div>
        </div>
    `;

    if (data.all_passed) {
        html += `
            <div style="text-align: center; padding: 40px;">
                <div style="font-size: 64px;">✅</div>
                <h3>All validations passed!</h3>
                <p>No issues found.</p>
            </div>
        `;
    } else {
        html += '<div class="section"><h3>Validation Issues</h3>';
        data.validation_issues.forEach(issue => {
            html += `
                <div class="validation-issue">
                    <h4>${issue.type.replace(/_/g, ' ').toUpperCase()}</h4>
                    <p>${issue.message}</p>
                </div>
            `;
        });
        html += '</div>';
    }

    content.innerHTML = html;
}

// Helper functions
function renderIssueSection(title, issues) {
    if (issues.length === 0) return '';

    return `
        <div style="margin-bottom: 20px;">
            <strong>${title} (${issues.length})</strong>
            <ul class="issue-list">
                ${issues.map(i => `
                    <li>
                        <span class="identifier">${i.identifier}</span>
                        <span>${i.title}</span>
                        ${i.priorityLabel ? `<span class="priority ${i.priorityLabel.toLowerCase()}">${i.priorityLabel}</span>` : ''}
                    </li>
                `).join('')}
            </ul>
        </div>
    `;
}

function renderIssueTable(issues) {
    if (issues.length === 0) return '<p>No issues found.</p>';

    return `
        <table class="issue-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Title</th>
                    <th>Priority</th>
                    <th>State</th>
                    <th>Assignee</th>
                    <th>Due Date</th>
                </tr>
            </thead>
            <tbody>
                ${issues.map(i => `
                    <tr>
                        <td><span class="identifier">${i.identifier}</span></td>
                        <td>${i.title}</td>
                        <td>${i.priorityLabel ? `<span class="priority ${i.priorityLabel.toLowerCase()}">${i.priorityLabel}</span>` : '-'}</td>
                        <td><span class="state-badge ${i.state.type}">${i.state.name}</span></td>
                        <td>${i.assignee ? i.assignee.name : 'Unassigned'}</td>
                        <td>${i.dueDate ? new Date(i.dueDate).toLocaleDateString() : '-'}</td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
}

function renderProjectSection(title, projects) {
    if (projects.length === 0) return '';

    return `
        <div class="section">
            <h3>${title} (${projects.length})</h3>
            <table class="project-table">
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>State</th>
                        <th>Progress</th>
                        <th>Start Date</th>
                        <th>Target Date</th>
                        <th>Lead</th>
                    </tr>
                </thead>
                <tbody>
                    ${projects.map(p => `
                        <tr>
                            <td><strong>${p.name}</strong></td>
                            <td><span class="state-badge ${p.state}">${p.state}</span></td>
                            <td>
                                <div class="progress-bar">
                                    <div class="progress-fill" style="width: ${(p.progress || 0) * 100}%"></div>
                                </div>
                                ${Math.round((p.progress || 0) * 100)}%
                            </td>
                            <td>${p.startDate ? new Date(p.startDate).toLocaleDateString() : '-'}</td>
                            <td>${p.targetDate ? new Date(p.targetDate).toLocaleDateString() : '-'}</td>
                            <td>${p.lead ? p.lead.name : '-'}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

function showError(message) {
    const content = document.getElementById('content');
    content.innerHTML = `
        <div class="error">
            <strong>Error:</strong> ${message}
        </div>
    `;
}

// Initialize on load
document.addEventListener('DOMContentLoaded', init);
