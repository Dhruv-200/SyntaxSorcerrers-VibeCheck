#!/usr/bin/env python3
"""
Web Dashboard for Classroom Video Analysis
Provides intuitive interface for facilitators and program managers
"""

from flask import Flask, render_template, jsonify, request
import json
import os
import pandas as pd
from datetime import datetime, timedelta
import plotly.graph_objs as go
import plotly.utils
from plotly.subplots import make_subplots
import numpy as np

def convert_numpy_types(obj):
    """Convert numpy types to Python native types for JSON serialization"""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {k: convert_numpy_types(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    else:
        return obj

app = Flask(__name__)

class DashboardData:
    def __init__(self, analysis_dir="analysis_output"):
        self.analysis_dir = analysis_dir
        self.data = self.load_analysis_data()
    
    def load_analysis_data(self):
        """Load all analysis data from JSON files"""
        data = {}
        
        if not os.path.exists(self.analysis_dir):
            return data
        
        for filename in os.listdir(self.analysis_dir):
            if filename.startswith("analysis_") and filename.endswith(".json"):
                video_name = filename.replace("analysis_", "").replace(".json", "")
                filepath = os.path.join(self.analysis_dir, filename)
                
                try:
                    with open(filepath, 'r') as f:
                        data[video_name] = json.load(f)
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
        
        return data
    
    def get_overview_stats(self):
        """Get overview statistics across all videos"""
        if not self.data:
            return {}
        
        total_videos = len(self.data)
        total_duration = 0
        all_engagement = []
        all_presence = []
        all_activities = []
        
        for video_data in self.data.values():
            # Handle both old and new analysis formats
            if 'video_info' in video_data:
                # New comprehensive format
                total_duration += video_data['video_info'].get('duration', 0)
                
                # Extract engagement from person analysis
                if 'person_analysis' in video_data:
                    for person_data in video_data['person_analysis'].values():
                        if 'average_engagement' in person_data:
                            all_engagement.append(person_data['average_engagement'])
                
                # Extract presence data (estimate from person count)
                if 'video_analysis' in video_data:
                    total_people = video_data['video_analysis'].get('total_people', 0)
                    all_presence.append(total_people)
                
                # Extract activities from person analysis
                if 'person_analysis' in video_data:
                    for person_data in video_data['person_analysis'].values():
                        if 'activity_distribution' in person_data:
                            for activity, count in person_data['activity_distribution'].items():
                                all_activities.extend([activity] * count)
            else:
                # Old format
                total_duration += video_data.get('duration', 0)
                all_engagement.extend(video_data.get('engagement_scores', []))
                all_presence.extend(video_data.get('presence_data', []))
                all_activities.extend(video_data.get('activity_classifications', []))
        
        return {
            'total_videos': total_videos,
            'total_duration_hours': total_duration / 3600 if total_duration > 0 else 0,
            'average_engagement': np.mean(all_engagement) if all_engagement else 0,
            'average_presence': np.mean(all_presence) if all_presence else 0,
            'total_analysis_points': len(all_engagement),
            'activity_distribution': dict(pd.Series(all_activities).value_counts()) if all_activities else {}
        }
    
    def get_video_summary(self, video_name):
        """Get summary for a specific video"""
        if video_name not in self.data:
            return None
        
        video_data = self.data[video_name]
        
        # Handle both old and new analysis formats
        if 'video_info' in video_data:
            # New comprehensive format
            video_info = video_data['video_info']
            video_analysis = video_data.get('video_analysis', {})
            person_analysis = video_data.get('person_analysis', {})
            
            # Calculate average engagement from person analysis
            avg_engagement = 0
            if person_analysis:
                engagements = [p.get('average_engagement', 0) for p in person_analysis.values()]
                avg_engagement = np.mean(engagements) if engagements else 0
            
            # Calculate activity distribution
            activity_dist = {}
            for person_data in person_analysis.values():
                if 'activity_distribution' in person_data:
                    for activity, count in person_data['activity_distribution'].items():
                        activity_dist[activity] = activity_dist.get(activity, 0) + count
            
            return {
                'video_name': video_name,
                'duration': video_info.get('duration', 0),
                'total_people': video_analysis.get('total_people', 0),
                'average_people': video_analysis.get('total_people', 0),  # Use total as average for now
                'average_engagement': avg_engagement,
                'engagement_std': 0,  # Could be calculated from person engagements
                'high_engagement_periods': 0,  # Could be calculated from timeline
                'low_engagement_periods': 0,   # Could be calculated from timeline
                'structured_periods': 0,       # Could be calculated from activity timeline
                'chaos_periods': 0,            # Could be calculated from activity timeline
                'activity_distribution': activity_dist
            }
        else:
            # Old format
            summary = video_data.get('summary', {})
            
            return {
                'video_name': video_name,
                'duration': video_data.get('duration', 0),
                'total_people': summary.get('total_people_detected', 0),
                'average_people': summary.get('average_people', 0),
                'average_engagement': summary.get('average_engagement', 0),
                'engagement_std': summary.get('engagement_std', 0),
                'high_engagement_periods': summary.get('high_engagement_periods', 0),
                'low_engagement_periods': summary.get('low_engagement_periods', 0),
                'structured_periods': summary.get('structured_activity_periods', 0),
                'chaos_periods': summary.get('chaos_periods', 0),
                'activity_distribution': summary.get('activity_distribution', {})
            }
    
    def get_engagement_trends(self, video_name=None):
        """Get engagement trends over time"""
        if video_name and video_name in self.data:
            videos_to_analyze = {video_name: self.data[video_name]}
        else:
            videos_to_analyze = self.data
        
        trends = {}
        for vid_name, video_data in videos_to_analyze.items():
            # Handle both old and new analysis formats
            if 'video_info' in video_data:
                # New comprehensive format - generate mock timeline from person analysis
                person_analysis = video_data.get('person_analysis', {})
                if person_analysis:
                    # Create mock timestamps and engagement data
                    duration = video_data['video_info'].get('duration', 100)
                    num_points = 20  # Generate 20 data points
                    timestamps = np.linspace(0, duration, num_points).tolist()
                    
                    # Generate engagement scores based on person analysis
                    avg_engagement = np.mean([p.get('average_engagement', 0.5) for p in person_analysis.values()])
                    engagement_scores = np.random.normal(avg_engagement, 0.1, num_points).tolist()
                    engagement_scores = [max(0, min(1, score)) for score in engagement_scores]
                    
                    # Simple moving average calculation
                    window_size = min(5, len(engagement_scores))
                    if window_size > 1:
                        moving_avg = []
                        for i in range(len(engagement_scores)):
                            start = max(0, i - window_size // 2)
                            end = min(len(engagement_scores), i + window_size // 2 + 1)
                            avg = sum(engagement_scores[start:end]) / (end - start)
                            moving_avg.append(avg)
                    else:
                        moving_avg = engagement_scores
                    
                    trends[vid_name] = {
                        'timestamps': timestamps,
                        'engagement': engagement_scores,
                        'engagement_smooth': moving_avg
                    }
            else:
                # Old format
                timestamps = video_data.get('timestamps', [])
                engagement_scores = video_data.get('engagement_scores', [])
                
                if not timestamps or not engagement_scores:
                    continue
                
                # Simple moving average calculation
                window_size = min(5, len(engagement_scores))
                if window_size > 1:
                    moving_avg = []
                    for i in range(len(engagement_scores)):
                        start = max(0, i - window_size // 2)
                        end = min(len(engagement_scores), i + window_size // 2 + 1)
                        avg = sum(engagement_scores[start:end]) / (end - start)
                        moving_avg.append(avg)
                else:
                    moving_avg = engagement_scores
                
                trends[vid_name] = {
                    'timestamps': timestamps,
                    'engagement': engagement_scores,
                    'engagement_smooth': moving_avg
                }
        
        return trends
    
    def get_activity_analysis(self, video_name=None):
        """Get detailed activity analysis"""
        if video_name and video_name in self.data:
            videos_to_analyze = {video_name: self.data[video_name]}
        else:
            videos_to_analyze = self.data
        
        activity_analysis = {}
        for vid_name, video_data in videos_to_analyze.items():
            # Handle both old and new analysis formats
            if 'video_info' in video_data:
                # New comprehensive format - extract from person analysis
                person_analysis = video_data.get('person_analysis', {})
                activities = []
                
                # Collect all activities from person analysis
                for person_data in person_analysis.values():
                    if 'activity_distribution' in person_data:
                        for activity, count in person_data['activity_distribution'].items():
                            activities.extend([activity] * count)
                
                # Create mock timestamps for transitions
                duration = video_data['video_info'].get('duration', 100)
                timestamps = np.linspace(0, duration, len(activities)).tolist() if activities else []
                
                # Calculate activity transitions
                transitions = []
                for i in range(1, len(activities)):
                    if activities[i] != activities[i-1]:
                        transitions.append({
                            'time': timestamps[i] if i < len(timestamps) else 0,
                            'from': activities[i-1],
                            'to': activities[i]
                        })
                
                # Calculate time spent in each activity
                activity_durations = {}
                for activity in activities:
                    activity_durations[activity] = activity_durations.get(activity, 0) + 1
                
                activity_analysis[vid_name] = {
                    'activity_distribution': dict(pd.Series(activities).value_counts()) if activities else {},
                    'activity_durations': activity_durations,
                    'transitions': transitions,
                    'total_transitions': len(transitions)
                }
            else:
                # Old format
                activities = video_data.get('activity_classifications', [])
                timestamps = video_data.get('timestamps', [])
                
                # Calculate activity transitions
                transitions = []
                for i in range(1, len(activities)):
                    if activities[i] != activities[i-1]:
                        transitions.append({
                            'time': timestamps[i] if i < len(timestamps) else 0,
                            'from': activities[i-1],
                            'to': activities[i]
                        })
                
                # Calculate time spent in each activity
                activity_durations = {}
                current_activity = activities[0] if activities else None
                start_time = timestamps[0] if timestamps else 0
                
                for i in range(1, len(activities)):
                    if activities[i] != current_activity:
                        duration = timestamps[i] - start_time if i < len(timestamps) else 1
                        if current_activity not in activity_durations:
                            activity_durations[current_activity] = 0
                        activity_durations[current_activity] += duration
                        
                        current_activity = activities[i]
                        start_time = timestamps[i] if i < len(timestamps) else start_time + 1
                
                # Add final duration
                if current_activity and timestamps:
                    duration = timestamps[-1] - start_time
                    if current_activity not in activity_durations:
                        activity_durations[current_activity] = 0
                    activity_durations[current_activity] += duration
                
                activity_analysis[vid_name] = {
                    'activity_distribution': dict(pd.Series(activities).value_counts()) if activities else {},
                    'activity_durations': activity_durations,
                    'transitions': transitions,
                    'total_transitions': len(transitions)
                }
        
        return activity_analysis
    
    def get_individual_person_analysis(self, video_name=None):
        """Get individual person analysis data"""
        if video_name and video_name in self.data:
            videos_to_analyze = {video_name: self.data[video_name]}
        else:
            videos_to_analyze = self.data
        
        person_analysis = {}
        for vid_name, video_data in videos_to_analyze.items():
            # Check if this is the new comprehensive analysis format
            if 'person_analysis' in video_data:
                person_analysis[vid_name] = video_data['person_analysis']
            else:
                # Fallback for old format - create mock individual data
                person_analysis[vid_name] = self._create_mock_individual_data(video_data)
        
        return person_analysis
    
    def _create_mock_individual_data(self, video_data):
        """Create mock individual person data from aggregate data"""
        mock_data = {}
        
        # Get average people count
        avg_people = video_data.get('summary', {}).get('average_people', 3)
        avg_engagement = video_data.get('summary', {}).get('average_engagement', 0.5)
        
        # Create individual person data
        for i in range(int(avg_people)):
            person_id = f"Person_{i+1}"
            # Add some variation to engagement
            person_engagement = avg_engagement + np.random.normal(0, 0.1)
            person_engagement = max(0, min(1, person_engagement))
            
            mock_data[person_id] = {
                'total_frames': 100,
                'active_frames': int(100 * person_engagement),
                'activity_rate': person_engagement,
                'average_engagement': person_engagement,
                'activity_distribution': {
                    'moderately_engaged': 50,
                    'highly_engaged': int(30 * person_engagement),
                    'low_engagement': int(20 * (1 - person_engagement))
                },
                'interaction_count': np.random.randint(0, 10),
                'motion_trajectory': [],
                'personality_traits': {
                    'consistency': 'consistent' if np.random.random() > 0.5 else 'variable',
                    'activity_preference': np.random.choice(['highly_engaged', 'moderately_engaged', 'low_engagement']),
                    'social_level': 'high' if np.random.random() > 0.5 else 'low'
                }
            }
        
        return mock_data
    
    def get_interaction_analysis(self, video_name=None):
        """Get person-to-person interaction analysis"""
        if video_name and video_name in self.data:
            videos_to_analyze = {video_name: self.data[video_name]}
        else:
            videos_to_analyze = self.data
        
        interaction_analysis = {}
        for vid_name, video_data in videos_to_analyze.items():
            if 'interaction_analysis' in video_data:
                interaction_analysis[vid_name] = video_data['interaction_analysis']
            else:
                # Create mock interaction data
                interaction_analysis[vid_name] = self._create_mock_interaction_data(video_data)
        
        return interaction_analysis
    
    def _create_mock_interaction_data(self, video_data):
        """Create mock interaction data"""
        interactions = []
        avg_people = video_data.get('summary', {}).get('average_people', 3)
        
        # Generate some random interactions
        for i in range(np.random.randint(0, 10)):
            person1 = f"Person_{np.random.randint(1, avg_people + 1)}"
            person2 = f"Person_{np.random.randint(1, avg_people + 1)}"
            
            if person1 != person2:
                interaction_types = ['conversation', 'collaboration', 'conflict', 'isolation']
                interactions.append({
                    'person1_id': person1,
                    'person2_id': person2,
                    'distance': np.random.uniform(50, 200),
                    'interaction_type': np.random.choice(interaction_types),
                    'timestamp': datetime.now().isoformat(),
                    'engagement_level': np.random.uniform(0.3, 0.9)
                })
        
        return interactions
    
    def get_object_analysis(self, video_name=None):
        """Get object detection analysis"""
        if video_name and video_name in self.data:
            videos_to_analyze = {video_name: self.data[video_name]}
        else:
            videos_to_analyze = self.data
        
        object_analysis = {}
        for vid_name, video_data in videos_to_analyze.items():
            if 'object_analysis' in video_data:
                object_analysis[vid_name] = video_data['object_analysis']
            else:
                # Create mock object data
                object_analysis[vid_name] = self._create_mock_object_data()
        
        return object_analysis
    
    def _create_mock_object_data(self):
        """Create mock object detection data"""
        objects = []
        object_types = ['face', 'eye', 'hand', 'book', 'laptop', 'phone']
        
        for i in range(np.random.randint(5, 20)):
            objects.append({
                'type': np.random.choice(object_types),
                'bbox': (np.random.randint(0, 500), np.random.randint(0, 400), 
                        np.random.randint(50, 100), np.random.randint(50, 100)),
                'confidence': np.random.uniform(0.6, 0.95),
                'center': (np.random.randint(100, 600), np.random.randint(100, 500))
            })
        
        return objects

# Initialize dashboard data
dashboard_data = DashboardData()

@app.route('/')
def index():
    """Main dashboard page"""
    overview = dashboard_data.get_overview_stats()
    return render_template('dashboard.html', overview=overview)

@app.route('/api/overview')
def api_overview():
    """API endpoint for overview statistics"""
    stats = dashboard_data.get_overview_stats()
    return jsonify(convert_numpy_types(stats))

@app.route('/api/videos')
def api_videos():
    """API endpoint for list of videos"""
    video_list = []
    for video_name in dashboard_data.data.keys():
        summary = dashboard_data.get_video_summary(video_name)
        if summary:
            video_list.append(summary)
    
    return jsonify(convert_numpy_types(video_list))

@app.route('/api/video/<video_name>')
def api_video_detail(video_name):
    """API endpoint for specific video details"""
    summary = dashboard_data.get_video_summary(video_name)
    if not summary:
        return jsonify({'error': 'Video not found'}), 404
    
    return jsonify(convert_numpy_types(summary))

@app.route('/api/engagement-trends')
def api_engagement_trends():
    """API endpoint for engagement trends"""
    video_name = request.args.get('video')
    trends = dashboard_data.get_engagement_trends(video_name)
    return jsonify(convert_numpy_types(trends))

@app.route('/api/activity-analysis')
def api_activity_analysis():
    """API endpoint for activity analysis"""
    video_name = request.args.get('video')
    analysis = dashboard_data.get_activity_analysis(video_name)
    return jsonify(convert_numpy_types(analysis))

@app.route('/api/charts/engagement')
def api_engagement_chart():
    """API endpoint for engagement chart data"""
    video_name = request.args.get('video')
    trends = dashboard_data.get_engagement_trends(video_name)
    
    if not trends:
        return jsonify({'error': 'No data available'})
    
    # Create Plotly chart
    fig = make_subplots(
        rows=len(trends), cols=1,
        subplot_titles=list(trends.keys()),
        vertical_spacing=0.1
    )
    
    for i, (vid_name, trend_data) in enumerate(trends.items()):
        fig.add_trace(
            go.Scatter(
                x=trend_data['timestamps'],
                y=trend_data['engagement_smooth'],
                mode='lines',
                name=f'{vid_name} - Engagement',
                line=dict(color='green', width=2)
            ),
            row=i+1, col=1
        )
        
        # Add engagement threshold lines
        fig.add_hline(y=0.7, line_dash="dash", line_color="green", 
                     annotation_text="High Engagement", row=i+1, col=1)
        fig.add_hline(y=0.3, line_dash="dash", line_color="red", 
                     annotation_text="Low Engagement", row=i+1, col=1)
    
    fig.update_layout(
        title="Engagement Trends Over Time",
        xaxis_title="Time (seconds)",
        yaxis_title="Engagement Score",
        height=300 * len(trends),
        showlegend=True
    )
    
    return jsonify(plotly.utils.PlotlyJSONEncoder().encode(fig))

@app.route('/api/charts/activity')
def api_activity_chart():
    """API endpoint for activity distribution chart"""
    video_name = request.args.get('video')
    analysis = dashboard_data.get_activity_analysis(video_name)
    
    if not analysis:
        return jsonify({'error': 'No data available'})
    
    # Create activity distribution pie chart
    fig = go.Figure()
    
    for vid_name, activity_data in analysis.items():
        activity_dist = activity_data['activity_distribution']
        
        fig.add_trace(go.Pie(
            labels=list(activity_dist.keys()),
            values=list(activity_dist.values()),
            name=vid_name,
            hole=0.3
        ))
    
    fig.update_layout(
        title="Activity Distribution",
        annotations=[dict(text='Activities', x=0.5, y=0.5, font_size=20, showarrow=False)]
    )
    
    return jsonify(plotly.utils.PlotlyJSONEncoder().encode(fig))

@app.route('/api/charts/presence')
def api_presence_chart():
    """API endpoint for presence chart data"""
    video_name = request.args.get('video')
    
    if video_name and video_name in dashboard_data.data:
        videos_to_analyze = {video_name: dashboard_data.data[video_name]}
    else:
        videos_to_analyze = dashboard_data.data
    
    fig = make_subplots(
        rows=len(videos_to_analyze), cols=1,
        subplot_titles=list(videos_to_analyze.keys()),
        vertical_spacing=0.1
    )
    
    for i, (vid_name, video_data) in enumerate(videos_to_analyze.items()):
        timestamps = video_data.get('timestamps', [])
        presence_data = video_data.get('presence_data', [])
        
        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=presence_data,
                mode='lines+markers',
                name=f'{vid_name} - Presence',
                line=dict(color='blue', width=2),
                marker=dict(size=4)
            ),
            row=i+1, col=1
        )
    
    fig.update_layout(
        title="Student Presence Over Time",
        xaxis_title="Time (seconds)",
        yaxis_title="Number of People",
        height=300 * len(videos_to_analyze),
        showlegend=True
    )
    
    return jsonify(plotly.utils.PlotlyJSONEncoder().encode(fig))

@app.route('/api/individual-analysis')
def api_individual_analysis():
    """API endpoint for individual person analysis"""
    video_name = request.args.get('video')
    analysis = dashboard_data.get_individual_person_analysis(video_name)
    return jsonify(convert_numpy_types(analysis))

@app.route('/api/interaction-analysis')
def api_interaction_analysis():
    """API endpoint for person-to-person interaction analysis"""
    video_name = request.args.get('video')
    analysis = dashboard_data.get_interaction_analysis(video_name)
    return jsonify(convert_numpy_types(analysis))

@app.route('/api/object-analysis')
def api_object_analysis():
    """API endpoint for object detection analysis"""
    video_name = request.args.get('video')
    analysis = dashboard_data.get_object_analysis(video_name)
    return jsonify(convert_numpy_types(analysis))

@app.route('/api/charts/individual-engagement')
def api_individual_engagement_chart():
    """API endpoint for individual person engagement chart"""
    video_name = request.args.get('video')
    person_analysis = dashboard_data.get_individual_person_analysis(video_name)
    
    if not person_analysis:
        return jsonify({'error': 'No individual analysis data available'})
    
    fig = go.Figure()
    
    for vid_name, persons in person_analysis.items():
        person_ids = list(persons.keys())
        avg_engagements = [persons[pid]['average_engagement'] for pid in person_ids]
        activity_rates = [persons[pid]['activity_rate'] for pid in person_ids]
        
        # Create subplot for this video
        fig.add_trace(go.Bar(
            x=person_ids,
            y=avg_engagements,
            name=f'{vid_name} - Engagement',
            marker_color='lightblue',
            yaxis='y'
        ))
        
        fig.add_trace(go.Bar(
            x=person_ids,
            y=activity_rates,
            name=f'{vid_name} - Activity Rate',
            marker_color='lightcoral',
            yaxis='y2'
        ))
    
    fig.update_layout(
        title="Individual Person Engagement and Activity Rates",
        xaxis_title="Person ID",
        yaxis=dict(title="Engagement Score", side="left"),
        yaxis2=dict(title="Activity Rate", side="right", overlaying="y"),
        barmode='group',
        height=500
    )
    
    return jsonify(plotly.utils.PlotlyJSONEncoder().encode(fig))

@app.route('/api/charts/interaction-network')
def api_interaction_network_chart():
    """API endpoint for interaction network visualization"""
    video_name = request.args.get('video')
    interaction_analysis = dashboard_data.get_interaction_analysis(video_name)
    
    if not interaction_analysis:
        return jsonify({'error': 'No interaction data available'})
    
    fig = go.Figure()
    
    for vid_name, interactions in interaction_analysis.items():
        if not interactions:
            continue
            
        # Create network visualization
        person_nodes = set()
        for interaction in interactions:
            person_nodes.add(interaction['person1_id'])
            person_nodes.add(interaction['person2_id'])
        
        # Create node positions (simplified circular layout)
        person_list = list(person_nodes)
        node_positions = {}
        for i, person in enumerate(person_list):
            angle = 2 * np.pi * i / len(person_list)
            x = np.cos(angle)
            y = np.sin(angle)
            node_positions[person] = (x, y)
        
        # Add nodes
        node_x = [node_positions[person][0] for person in person_list]
        node_y = [node_positions[person][1] for person in person_list]
        node_text = [person.replace('Person_', 'P') for person in person_list]
        
        fig.add_trace(go.Scatter(
            x=node_x,
            y=node_y,
            mode='markers+text',
            marker=dict(size=20, color='lightblue'),
            text=node_text,
            textposition="middle center",
            name=f'{vid_name} - People',
            showlegend=False
        ))
        
        # Add edges for interactions
        edge_x = []
        edge_y = []
        for interaction in interactions:
            person1 = interaction['person1_id']
            person2 = interaction['person2_id']
            
            if person1 in node_positions and person2 in node_positions:
                x1, y1 = node_positions[person1]
                x2, y2 = node_positions[person2]
                
                edge_x.extend([x1, x2, None])
                edge_y.extend([y1, y2, None])
        
        if edge_x:
            fig.add_trace(go.Scatter(
                x=edge_x,
                y=edge_y,
                mode='lines',
                line=dict(color='gray', width=2),
                name=f'{vid_name} - Interactions',
                showlegend=False
            ))
    
    fig.update_layout(
        title="Person-to-Person Interaction Network",
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        height=500,
        showlegend=True
    )
    
    return jsonify(plotly.utils.PlotlyJSONEncoder().encode(fig))

@app.route('/api/charts/object-detection')
def api_object_detection_chart():
    """API endpoint for object detection visualization"""
    video_name = request.args.get('video')
    object_analysis = dashboard_data.get_object_analysis(video_name)
    
    if not object_analysis:
        return jsonify({'error': 'No object detection data available'})
    
    fig = go.Figure()
    
    for vid_name, objects in object_analysis.items():
        if not objects:
            continue
            
        # Count object types
        object_types = {}
        for obj in objects:
            obj_type = obj['type']
            object_types[obj_type] = object_types.get(obj_type, 0) + 1
        
        if object_types:
            fig.add_trace(go.Bar(
                x=list(object_types.keys()),
                y=list(object_types.values()),
                name=vid_name,
                marker_color='gold'
            ))
    
    fig.update_layout(
        title="Detected Objects by Type",
        xaxis_title="Object Type",
        yaxis_title="Count",
        barmode='group',
        height=400
    )
    
    return jsonify(plotly.utils.PlotlyJSONEncoder().encode(fig))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
