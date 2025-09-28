// Dashboard JavaScript functionality
let currentVideo = '';
let dashboardData = {};

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', function() {
    loadOverviewData();
    loadVideoList();
    setupEventListeners();
});

function setupEventListeners() {
    // Tab change events
    document.querySelectorAll('[data-bs-toggle="tab"]').forEach(tab => {
        tab.addEventListener('shown.bs.tab', function(event) {
            const target = event.target.getAttribute('data-bs-target');
            switch(target) {
                case '#engagement':
                    loadEngagementData();
                    break;
                case '#activity':
                    loadActivityData();
                    break;
                case '#presence':
                    loadPresenceData();
                    break;
                case '#individual':
                    loadIndividualData();
                    break;
                case '#interactions':
                    loadInteractionData();
                    break;
                case '#objects':
                    loadObjectData();
                    break;
            }
        });
    });
}

async function loadOverviewData() {
    try {
        const response = await fetch('/api/overview');
        const data = await response.json();
        
        // Update overview statistics
        document.getElementById('total-videos').textContent = data.total_videos || 0;
        document.getElementById('avg-presence').textContent = (data.average_presence || 0).toFixed(1);
        document.getElementById('avg-engagement').textContent = (data.average_engagement || 0).toFixed(2);
        document.getElementById('total-duration').textContent = (data.total_duration_hours || 0).toFixed(1);
        
        // Create overview charts
        createActivityDistributionChart(data.activity_distribution);
        createVideoComparisonChart();
        
    } catch (error) {
        console.error('Error loading overview data:', error);
        showError('Failed to load overview data');
    }
}

async function loadVideoList() {
    try {
        const response = await fetch('/api/videos');
        const videos = await response.json();
        
        const select = document.getElementById('video-select');
        select.innerHTML = '<option value="">All Videos</option>';
        
        videos.forEach(video => {
            const option = document.createElement('option');
            option.value = video.video_name;
            option.textContent = `${video.video_name} (${(video.duration / 60).toFixed(1)} min)`;
            select.appendChild(option);
        });
        
    } catch (error) {
        console.error('Error loading video list:', error);
    }
}

function loadVideoDetails() {
    const select = document.getElementById('video-select');
    currentVideo = select.value;
    
    // Refresh all charts with new video selection
    if (currentVideo) {
        loadEngagementData();
        loadActivityData();
        loadPresenceData();
    } else {
        loadOverviewData();
    }
}

async function loadEngagementData() {
    try {
        const url = currentVideo ? `/api/engagement-trends?video=${currentVideo}` : '/api/engagement-trends';
        const response = await fetch(url);
        const data = await response.json();
        
        createEngagementTrendsChart(data);
        createEngagementDistributionChart(data);
        createEngagementInsights(data);
        
    } catch (error) {
        console.error('Error loading engagement data:', error);
    }
}

async function loadActivityData() {
    try {
        const url = currentVideo ? `/api/activity-analysis?video=${currentVideo}` : '/api/activity-analysis';
        const response = await fetch(url);
        const data = await response.json();
        
        createActivityTimelineChart(data);
        createActivityPieChart(data);
        createActivityTransitions(data);
        
    } catch (error) {
        console.error('Error loading activity data:', error);
    }
}

async function loadPresenceData() {
    try {
        const url = currentVideo ? `/api/charts/presence?video=${currentVideo}` : '/api/charts/presence';
        const response = await fetch(url);
        const data = await response.json();
        
        if (data.error) {
            showError(data.error);
            return;
        }
        
        const plotData = JSON.parse(data);
        Plotly.newPlot('presence-timeline-chart', plotData.data, plotData.layout, {responsive: true});
        
        createPresenceDistributionChart();
        createAttendanceInsights();
        
    } catch (error) {
        console.error('Error loading presence data:', error);
    }
}

function createActivityDistributionChart(activityDistribution) {
    if (!activityDistribution || Object.keys(activityDistribution).length === 0) {
        document.getElementById('activity-distribution-chart').innerHTML = '<p class="text-muted">No activity data available</p>';
        return;
    }
    
    const labels = Object.keys(activityDistribution);
    const values = Object.values(activityDistribution);
    
    const colors = {
        'structured_group_work': '#28a745',
        'lecture_presentation': '#007bff',
        'chaos_unstructured': '#dc3545',
        'focused_individual': '#ffc107',
        'low_engagement': '#6c757d',
        'empty': '#343a40',
        'mixed_activity': '#6f42c1',
        'unknown': '#fd7e14'
    };
    
    const trace = {
        labels: labels,
        values: values,
        type: 'pie',
        marker: {
            colors: labels.map(label => colors[label] || '#6c757d')
        },
        textinfo: 'label+percent',
        textposition: 'outside'
    };
    
    const layout = {
        margin: {t: 0, b: 0, l: 0, r: 0},
        showlegend: true,
        legend: {
            orientation: 'v',
            x: 1.05,
            y: 0.5
        }
    };
    
    Plotly.newPlot('activity-distribution-chart', [trace], layout, {responsive: true});
}

async function createVideoComparisonChart() {
    try {
        const response = await fetch('/api/videos');
        const videos = await response.json();
        
        if (videos.length === 0) {
            document.getElementById('video-comparison-chart').innerHTML = '<p class="text-muted">No video data available</p>';
            return;
        }
        
        const videoNames = videos.map(v => v.video_name);
        const avgEngagements = videos.map(v => v.average_engagement);
        const avgPresence = videos.map(v => v.average_people);
        
        const trace1 = {
            x: videoNames,
            y: avgEngagements,
            type: 'bar',
            name: 'Average Engagement',
            marker: {color: '#28a745'}
        };
        
        const trace2 = {
            x: videoNames,
            y: avgPresence,
            type: 'bar',
            name: 'Average Presence',
            marker: {color: '#007bff'},
            yaxis: 'y2'
        };
        
        const layout = {
            title: 'Video Comparison',
            xaxis: {title: 'Videos'},
            yaxis: {title: 'Engagement Score', side: 'left'},
            yaxis2: {title: 'People Count', side: 'right', overlaying: 'y'},
            barmode: 'group'
        };
        
        Plotly.newPlot('video-comparison-chart', [trace1, trace2], layout, {responsive: true});
        
    } catch (error) {
        console.error('Error creating video comparison chart:', error);
    }
}

function createEngagementTrendsChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('engagement-trends-chart').innerHTML = '<p class="text-muted">No engagement data available</p>';
        return;
    }
    
    const traces = [];
    const colors = ['#28a745', '#007bff', '#ffc107', '#dc3545', '#6f42c1'];
    
    Object.entries(data).forEach(([videoName, trendData], index) => {
        traces.push({
            x: trendData.timestamps,
            y: trendData.engagement_smooth,
            type: 'scatter',
            mode: 'lines',
            name: videoName,
            line: {color: colors[index % colors.length], width: 2}
        });
        
        // Add threshold lines for first video only
        if (index === 0) {
            traces.push({
                x: trendData.timestamps,
                y: Array(trendData.timestamps.length).fill(0.7),
                type: 'scatter',
                mode: 'lines',
                name: 'High Engagement Threshold',
                line: {color: 'green', dash: 'dash', width: 1},
                showlegend: false
            });
            
            traces.push({
                x: trendData.timestamps,
                y: Array(trendData.timestamps.length).fill(0.3),
                type: 'scatter',
                mode: 'lines',
                name: 'Low Engagement Threshold',
                line: {color: 'red', dash: 'dash', width: 1},
                showlegend: false
            });
        }
    });
    
    const layout = {
        title: 'Engagement Trends Over Time',
        xaxis: {title: 'Time (seconds)'},
        yaxis: {title: 'Engagement Score', range: [0, 1]},
        hovermode: 'x unified'
    };
    
    Plotly.newPlot('engagement-trends-chart', traces, layout, {responsive: true});
}

function createEngagementDistributionChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('engagement-distribution-chart').innerHTML = '<p class="text-muted">No engagement data available</p>';
        return;
    }
    
    // Collect all engagement scores
    let allEngagements = [];
    Object.values(data).forEach(trendData => {
        allEngagements = allEngagements.concat(trendData.engagement);
    });
    
    if (allEngagements.length === 0) {
        document.getElementById('engagement-distribution-chart').innerHTML = '<p class="text-muted">No engagement data available</p>';
        return;
    }
    
    const trace = {
        x: allEngagements,
        type: 'histogram',
        nbinsx: 20,
        marker: {color: '#28a745', opacity: 0.7}
    };
    
    const layout = {
        title: 'Engagement Score Distribution',
        xaxis: {title: 'Engagement Score'},
        yaxis: {title: 'Frequency'}
    };
    
    Plotly.newPlot('engagement-distribution-chart', [trace], layout, {responsive: true});
}

function createEngagementInsights(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('engagement-insights').innerHTML = '<p class="text-muted">No engagement data available</p>';
        return;
    }
    
    // Calculate insights
    let allEngagements = [];
    Object.values(data).forEach(trendData => {
        allEngagements = allEngagements.concat(trendData.engagement);
    });
    
    if (allEngagements.length === 0) {
        document.getElementById('engagement-insights').innerHTML = '<p class="text-muted">No engagement data available</p>';
        return;
    }
    
    const avgEngagement = allEngagements.reduce((a, b) => a + b, 0) / allEngagements.length;
    const highEngagement = allEngagements.filter(e => e > 0.7).length;
    const lowEngagement = allEngagements.filter(e => e < 0.3).length;
    const totalPoints = allEngagements.length;
    
    const insights = `
        <div class="row">
            <div class="col-12">
                <div class="alert alert-info">
                    <h6><i class="fas fa-lightbulb"></i> Engagement Insights</h6>
                    <ul class="mb-0">
                        <li><strong>Average Engagement:</strong> ${avgEngagement.toFixed(2)}</li>
                        <li><strong>High Engagement Periods:</strong> ${highEngagement} (${(highEngagement/totalPoints*100).toFixed(1)}%)</li>
                        <li><strong>Low Engagement Periods:</strong> ${lowEngagement} (${(lowEngagement/totalPoints*100).toFixed(1)}%)</li>
                        <li><strong>Engagement Consistency:</strong> ${getEngagementConsistency(avgEngagement)}</li>
                    </ul>
                </div>
            </div>
        </div>
    `;
    
    document.getElementById('engagement-insights').innerHTML = insights;
}

function getEngagementConsistency(avgEngagement) {
    if (avgEngagement > 0.7) return '<span class="text-success">Excellent</span>';
    if (avgEngagement > 0.5) return '<span class="text-warning">Good</span>';
    return '<span class="text-danger">Needs Improvement</span>';
}

function createActivityTimelineChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('activity-timeline-chart').innerHTML = '<p class="text-muted">No activity data available</p>';
        return;
    }
    
    // This would require more complex data processing
    // For now, show a placeholder
    document.getElementById('activity-timeline-chart').innerHTML = '<p class="text-muted">Activity timeline chart will be implemented with detailed video analysis</p>';
}

function createActivityPieChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('activity-pie-chart').innerHTML = '<p class="text-muted">No activity data available</p>';
        return;
    }
    
    // Aggregate activity data across all videos
    const activityCounts = {};
    Object.values(data).forEach(videoData => {
        Object.entries(videoData.activity_distribution).forEach(([activity, count]) => {
            activityCounts[activity] = (activityCounts[activity] || 0) + count;
        });
    });
    
    if (Object.keys(activityCounts).length === 0) {
        document.getElementById('activity-pie-chart').innerHTML = '<p class="text-muted">No activity data available</p>';
        return;
    }
    
    const labels = Object.keys(activityCounts);
    const values = Object.values(activityCounts);
    
    const colors = {
        'structured_group_work': '#28a745',
        'lecture_presentation': '#007bff',
        'chaos_unstructured': '#dc3545',
        'focused_individual': '#ffc107',
        'low_engagement': '#6c757d',
        'empty': '#343a40',
        'mixed_activity': '#6f42c1',
        'unknown': '#fd7e14'
    };
    
    const trace = {
        labels: labels,
        values: values,
        type: 'pie',
        marker: {
            colors: labels.map(label => colors[label] || '#6c757d')
        },
        textinfo: 'label+percent',
        textposition: 'outside'
    };
    
    const layout = {
        title: 'Activity Distribution',
        margin: {t: 50, b: 0, l: 0, r: 0}
    };
    
    Plotly.newPlot('activity-pie-chart', [trace], layout, {responsive: true});
}

function createActivityTransitions(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('activity-transitions').innerHTML = '<p class="text-muted">No activity data available</p>';
        return;
    }
    
    // Calculate total transitions
    let totalTransitions = 0;
    Object.values(data).forEach(videoData => {
        totalTransitions += videoData.total_transitions || 0;
    });
    
    const transitionsHtml = `
        <div class="alert alert-info">
            <h6><i class="fas fa-exchange-alt"></i> Activity Transitions</h6>
            <p><strong>Total Transitions:</strong> ${totalTransitions}</p>
            <p class="mb-0">Activity transitions indicate changes in classroom dynamics and can help identify optimal teaching moments.</p>
        </div>
    `;
    
    document.getElementById('activity-transitions').innerHTML = transitionsHtml;
}

function createPresenceDistributionChart() {
    // Placeholder for presence distribution chart
    document.getElementById('presence-distribution-chart').innerHTML = '<p class="text-muted">Presence distribution chart will be implemented with detailed analysis</p>';
}

function createAttendanceInsights() {
    const insights = `
        <div class="alert alert-success">
            <h6><i class="fas fa-user-check"></i> Attendance Insights</h6>
            <ul class="mb-0">
                <li><strong>Automated Detection:</strong> Student presence is automatically tracked without manual intervention</li>
                <li><strong>Real-time Monitoring:</strong> Continuous monitoring throughout the session</li>
                <li><strong>Attendance Patterns:</strong> Identify peak attendance times and patterns</li>
                <li><strong>Engagement Correlation:</strong> Presence data correlates with engagement levels</li>
            </ul>
        </div>
    `;
    
    document.getElementById('attendance-insights').innerHTML = insights;
}

function refreshData() {
    loadOverviewData();
    loadVideoList();
    if (currentVideo) {
        loadVideoDetails();
    }
    showSuccess('Data refreshed successfully');
}

function exportData() {
    // Implement data export functionality
    showInfo('Export functionality will be implemented');
}

function showEngagementTrends() {
    const engagementTab = document.getElementById('engagement-tab');
    engagementTab.click();
}

function showActivityAnalysis() {
    const activityTab = document.getElementById('activity-tab');
    activityTab.click();
}

function showPresenceTracking() {
    const presenceTab = document.getElementById('presence-tab');
    presenceTab.click();
}

function showError(message) {
    // Simple error display - could be enhanced with toast notifications
    console.error(message);
    alert('Error: ' + message);
}

function showSuccess(message) {
    // Simple success display - could be enhanced with toast notifications
    console.log(message);
}

function showInfo(message) {
    // Simple info display - could be enhanced with toast notifications
    console.log(message);
    alert('Info: ' + message);
}

// Individual Analysis Functions
async function loadIndividualData() {
    try {
        const url = currentVideo ? `/api/individual-analysis?video=${currentVideo}` : '/api/individual-analysis';
        const response = await fetch(url);
        const data = await response.json();
        
        createIndividualEngagementChart(data);
        createIndividualActivityChart(data);
        createIndividualSummary(data);
        
    } catch (error) {
        console.error('Error loading individual data:', error);
    }
}

async function loadInteractionData() {
    try {
        const url = currentVideo ? `/api/interaction-analysis?video=${currentVideo}` : '/api/interaction-analysis';
        const response = await fetch(url);
        const data = await response.json();
        
        createInteractionNetworkChart(data);
        createInteractionTypesChart(data);
        createInteractionInsights(data);
        
    } catch (error) {
        console.error('Error loading interaction data:', error);
    }
}

async function loadObjectData() {
    try {
        const url = currentVideo ? `/api/object-analysis?video=${currentVideo}` : '/api/object-analysis';
        const response = await fetch(url);
        const data = await response.json();
        
        createObjectDetectionChart(data);
        createObjectTypesChart(data);
        createObjectInsights(data);
        
    } catch (error) {
        console.error('Error loading object data:', error);
    }
}

function createIndividualEngagementChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('individual-engagement-chart').innerHTML = '<p class="text-muted">No individual analysis data available</p>';
        return;
    }
    
    // Use the API endpoint for individual engagement chart
    const url = currentVideo ? `/api/charts/individual-engagement?video=${currentVideo}` : '/api/charts/individual-engagement';
    
    fetch(url)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('individual-engagement-chart').innerHTML = '<p class="text-muted">' + data.error + '</p>';
                return;
            }
            
            const plotData = JSON.parse(data);
            Plotly.newPlot('individual-engagement-chart', plotData.data, plotData.layout, {responsive: true});
        })
        .catch(error => {
            console.error('Error loading individual engagement chart:', error);
            document.getElementById('individual-engagement-chart').innerHTML = '<p class="text-muted">Error loading chart</p>';
        });
}

function createIndividualActivityChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('individual-activity-chart').innerHTML = '<p class="text-muted">No individual analysis data available</p>';
        return;
    }
    
    // Create activity rate comparison chart
    const traces = [];
    const colors = ['#28a745', '#007bff', '#ffc107', '#dc3545', '#6f42c1'];
    
    Object.entries(data).forEach(([videoName, persons], index) => {
        const personIds = Object.keys(persons);
        const activityRates = personIds.map(pid => persons[pid].activity_rate);
        
        traces.push({
            x: personIds,
            y: activityRates,
            type: 'bar',
            name: videoName,
            marker: {color: colors[index % colors.length]}
        });
    });
    
    const layout = {
        title: 'Individual Activity Rates',
        xaxis: {title: 'Person ID'},
        yaxis: {title: 'Activity Rate'},
        barmode: 'group'
    };
    
    Plotly.newPlot('individual-activity-chart', traces, layout, {responsive: true});
}

function createIndividualSummary(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('individual-summary').innerHTML = '<p class="text-muted">No individual analysis data available</p>';
        return;
    }
    
    let summaryHtml = '<div class="row">';
    
    Object.entries(data).forEach(([videoName, persons]) => {
        summaryHtml += `
            <div class="col-12 mb-3">
                <h6>${videoName}</h6>
                <div class="table-responsive">
                    <table class="table table-sm">
                        <thead>
                            <tr>
                                <th>Person</th>
                                <th>Engagement</th>
                                <th>Activity Rate</th>
                                <th>Interactions</th>
                                <th>Traits</th>
                            </tr>
                        </thead>
                        <tbody>
        `;
        
        Object.entries(persons).forEach(([personId, personData]) => {
            const traits = personData.personality_traits || {};
            summaryHtml += `
                <tr>
                    <td>${personId}</td>
                    <td><span class="badge ${getEngagementBadgeClass(personData.average_engagement)}">${(personData.average_engagement * 100).toFixed(0)}%</span></td>
                    <td><span class="badge ${getActivityBadgeClass(personData.activity_rate)}">${(personData.activity_rate * 100).toFixed(0)}%</span></td>
                    <td>${personData.interaction_count}</td>
                    <td>${traits.consistency || 'unknown'}</td>
                </tr>
            `;
        });
        
        summaryHtml += `
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    });
    
    summaryHtml += '</div>';
    document.getElementById('individual-summary').innerHTML = summaryHtml;
}

function createInteractionNetworkChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('interaction-network-chart').innerHTML = '<p class="text-muted">No interaction data available</p>';
        return;
    }
    
    // Use the API endpoint for interaction network chart
    const url = currentVideo ? `/api/charts/interaction-network?video=${currentVideo}` : '/api/charts/interaction-network';
    
    fetch(url)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('interaction-network-chart').innerHTML = '<p class="text-muted">' + data.error + '</p>';
                return;
            }
            
            const plotData = JSON.parse(data);
            Plotly.newPlot('interaction-network-chart', plotData.data, plotData.layout, {responsive: true});
        })
        .catch(error => {
            console.error('Error loading interaction network chart:', error);
            document.getElementById('interaction-network-chart').innerHTML = '<p class="text-muted">Error loading chart</p>';
        });
}

function createInteractionTypesChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('interaction-types-chart').innerHTML = '<p class="text-muted">No interaction data available</p>';
        return;
    }
    
    // Aggregate interaction types across all videos
    const interactionTypes = {};
    Object.values(data).forEach(interactions => {
        interactions.forEach(interaction => {
            const type = interaction.interaction_type;
            interactionTypes[type] = (interactionTypes[type] || 0) + 1;
        });
    });
    
    if (Object.keys(interactionTypes).length === 0) {
        document.getElementById('interaction-types-chart').innerHTML = '<p class="text-muted">No interaction data available</p>';
        return;
    }
    
    const trace = {
        labels: Object.keys(interactionTypes),
        values: Object.values(interactionTypes),
        type: 'pie',
        marker: {
            colors: ['#28a745', '#007bff', '#ffc107', '#dc3545']
        }
    };
    
    const layout = {
        title: 'Interaction Types Distribution',
        margin: {t: 50, b: 0, l: 0, r: 0}
    };
    
    Plotly.newPlot('interaction-types-chart', [trace], layout, {responsive: true});
}

function createInteractionInsights(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('interaction-insights').innerHTML = '<p class="text-muted">No interaction data available</p>';
        return;
    }
    
    let totalInteractions = 0;
    let interactionTypes = {};
    let avgEngagement = 0;
    let engagementSum = 0;
    
    Object.values(data).forEach(interactions => {
        totalInteractions += interactions.length;
        interactions.forEach(interaction => {
            const type = interaction.interaction_type;
            interactionTypes[type] = (interactionTypes[type] || 0) + 1;
            engagementSum += interaction.engagement_level || 0;
        });
    });
    
    if (totalInteractions > 0) {
        avgEngagement = engagementSum / totalInteractions;
    }
    
    const insights = `
        <div class="alert alert-info">
            <h6><i class="fas fa-project-diagram"></i> Interaction Insights</h6>
            <ul class="mb-0">
                <li><strong>Total Interactions:</strong> ${totalInteractions}</li>
                <li><strong>Average Engagement:</strong> ${(avgEngagement * 100).toFixed(1)}%</li>
                <li><strong>Most Common Type:</strong> ${Object.keys(interactionTypes).reduce((a, b) => interactionTypes[a] > interactionTypes[b] ? a : b, 'N/A')}</li>
                <li><strong>Social Dynamics:</strong> ${getSocialDynamicsDescription(totalInteractions)}</li>
            </ul>
        </div>
    `;
    
    document.getElementById('interaction-insights').innerHTML = insights;
}

function createObjectDetectionChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('object-detection-chart').innerHTML = '<p class="text-muted">No object detection data available</p>';
        return;
    }
    
    // Use the API endpoint for object detection chart
    const url = currentVideo ? `/api/charts/object-detection?video=${currentVideo}` : '/api/charts/object-detection';
    
    fetch(url)
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                document.getElementById('object-detection-chart').innerHTML = '<p class="text-muted">' + data.error + '</p>';
                return;
            }
            
            const plotData = JSON.parse(data);
            Plotly.newPlot('object-detection-chart', plotData.data, plotData.layout, {responsive: true});
        })
        .catch(error => {
            console.error('Error loading object detection chart:', error);
            document.getElementById('object-detection-chart').innerHTML = '<p class="text-muted">Error loading chart</p>';
        });
}

function createObjectTypesChart(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('object-types-chart').innerHTML = '<p class="text-muted">No object detection data available</p>';
        return;
    }
    
    // Aggregate object types across all videos
    const objectTypes = {};
    Object.values(data).forEach(objects => {
        objects.forEach(obj => {
            const type = obj.type;
            objectTypes[type] = (objectTypes[type] || 0) + 1;
        });
    });
    
    if (Object.keys(objectTypes).length === 0) {
        document.getElementById('object-types-chart').innerHTML = '<p class="text-muted">No object detection data available</p>';
        return;
    }
    
    const trace = {
        x: Object.keys(objectTypes),
        y: Object.values(objectTypes),
        type: 'bar',
        marker: {color: '#ffc107'}
    };
    
    const layout = {
        title: 'Object Types Distribution',
        xaxis: {title: 'Object Type'},
        yaxis: {title: 'Count'}
    };
    
    Plotly.newPlot('object-types-chart', [trace], layout, {responsive: true});
}

function createObjectInsights(data) {
    if (!data || Object.keys(data).length === 0) {
        document.getElementById('object-insights').innerHTML = '<p class="text-muted">No object detection data available</p>';
        return;
    }
    
    let totalObjects = 0;
    let objectTypes = {};
    let avgConfidence = 0;
    let confidenceSum = 0;
    
    Object.values(data).forEach(objects => {
        totalObjects += objects.length;
        objects.forEach(obj => {
            const type = obj.type;
            objectTypes[type] = (objectTypes[type] || 0) + 1;
            confidenceSum += obj.confidence || 0;
        });
    });
    
    if (totalObjects > 0) {
        avgConfidence = confidenceSum / totalObjects;
    }
    
    const insights = `
        <div class="alert alert-warning">
            <h6><i class="fas fa-cube"></i> Object Detection Insights</h6>
            <ul class="mb-0">
                <li><strong>Total Objects Detected:</strong> ${totalObjects}</li>
                <li><strong>Average Confidence:</strong> ${(avgConfidence * 100).toFixed(1)}%</li>
                <li><strong>Most Common Object:</strong> ${Object.keys(objectTypes).reduce((a, b) => objectTypes[a] > objectTypes[b] ? a : b, 'N/A')}</li>
                <li><strong>Detection Quality:</strong> ${getDetectionQualityDescription(avgConfidence)}</li>
            </ul>
        </div>
    `;
    
    document.getElementById('object-insights').innerHTML = insights;
}

// Helper functions
function getEngagementBadgeClass(engagement) {
    if (engagement > 0.7) return 'bg-success';
    if (engagement > 0.5) return 'bg-warning';
    return 'bg-danger';
}

function getActivityBadgeClass(activity) {
    if (activity > 0.7) return 'bg-success';
    if (activity > 0.5) return 'bg-warning';
    return 'bg-danger';
}

function getSocialDynamicsDescription(totalInteractions) {
    if (totalInteractions > 20) return 'Highly interactive environment';
    if (totalInteractions > 10) return 'Moderately interactive environment';
    if (totalInteractions > 5) return 'Low interaction environment';
    return 'Minimal interaction detected';
}

function getDetectionQualityDescription(confidence) {
    if (confidence > 0.8) return 'High quality detection';
    if (confidence > 0.6) return 'Good detection quality';
    return 'Moderate detection quality';
}
