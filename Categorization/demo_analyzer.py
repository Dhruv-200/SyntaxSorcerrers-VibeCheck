#!/usr/bin/env python3
"""
Simplified Demo Video Analyzer for Classroom Analytics
This version creates sample data to demonstrate the system capabilities
"""

import json
import os
import random
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
import pandas as pd

class DemoVideoAnalyzer:
    def __init__(self, video_path: str):
        self.video_path = video_path
        self.video_name = os.path.splitext(os.path.basename(video_path))[0]
        
        # Simulate video properties based on filename
        self.duration = self.estimate_duration()
        self.fps = 30
        self.frame_count = int(self.duration * self.fps)
        
        # Analysis results
        self.presence_data = []
        self.engagement_scores = []
        self.activity_classifications = []
        self.timestamps = []
        
    def estimate_duration(self):
        """Estimate video duration based on filename patterns"""
        duration_map = {
            'Activity': 1800,    # 30 minutes
            'Activity2': 1800,   # 30 minutes
            'Choas': 2400,       # 40 minutes
            'Choas2': 2400,      # 40 minutes
            'Lecture': 3600,     # 60 minutes
            'Lecture1': 3600,    # 60 minutes
            'Lecture2': 3600,    # 60 minutes
            'Lecture3': 3600,    # 60 minutes
        }
        return duration_map.get(self.video_name, 1800)  # Default 30 minutes
    
    def generate_realistic_data(self):
        """Generate realistic classroom data based on video type"""
        interval_seconds = 10
        num_points = int(self.duration / interval_seconds)
        
        # Generate timestamps
        self.timestamps = [i * interval_seconds for i in range(num_points)]
        
        # Generate data based on video type
        if 'Lecture' in self.video_name:
            self.generate_lecture_data(num_points)
        elif 'Activity' in self.video_name:
            self.generate_activity_data(num_points)
        elif 'Choas' in self.video_name:
            self.generate_chaos_data(num_points)
        else:
            self.generate_mixed_data(num_points)
    
    def generate_lecture_data(self, num_points):
        """Generate data for lecture-style videos"""
        # Lectures typically have consistent presence and moderate engagement
        base_presence = random.randint(15, 25)
        base_engagement = 0.6
        
        for i in range(num_points):
            # Presence: slight variations around base
            presence = max(0, base_presence + random.randint(-3, 3))
            self.presence_data.append(presence)
            
            # Engagement: starts high, may dip in middle, recovers
            time_factor = i / num_points
            if time_factor < 0.2:  # Beginning - high engagement
                engagement = base_engagement + random.uniform(0.1, 0.2)
            elif time_factor < 0.8:  # Middle - moderate engagement
                engagement = base_engagement + random.uniform(-0.1, 0.1)
            else:  # End - engagement may drop
                engagement = base_engagement + random.uniform(-0.2, 0.1)
            
            engagement = max(0.1, min(1.0, engagement))
            self.engagement_scores.append(engagement)
            
            # Activity classification
            if engagement > 0.7:
                activity = 'lecture_presentation'
            elif engagement > 0.4:
                activity = 'structured_group_work'
            else:
                activity = 'low_engagement'
            
            self.activity_classifications.append(activity)
    
    def generate_activity_data(self, num_points):
        """Generate data for activity-style videos"""
        # Activities have variable presence and higher engagement
        base_presence = random.randint(12, 20)
        
        for i in range(num_points):
            # Presence: more variable in activities
            presence = max(0, base_presence + random.randint(-5, 5))
            self.presence_data.append(presence)
            
            # Engagement: generally higher, with peaks and valleys
            time_factor = i / num_points
            base_engagement = 0.7
            
            # Add some activity cycles
            cycle_factor = np.sin(time_factor * 4 * np.pi) * 0.2
            engagement = base_engagement + cycle_factor + random.uniform(-0.1, 0.1)
            engagement = max(0.1, min(1.0, engagement))
            self.engagement_scores.append(engagement)
            
            # Activity classification
            if engagement > 0.8:
                activity = 'structured_group_work'
            elif engagement > 0.5:
                activity = 'focused_individual'
            elif presence < 5:
                activity = 'low_engagement'
            else:
                activity = 'mixed_activity'
            
            self.activity_classifications.append(activity)
    
    def generate_chaos_data(self, num_points):
        """Generate data for chaos-style videos"""
        # Chaos videos have erratic presence and low engagement
        base_presence = random.randint(8, 18)
        
        for i in range(num_points):
            # Presence: very variable
            presence = max(0, base_presence + random.randint(-8, 8))
            self.presence_data.append(presence)
            
            # Engagement: generally low with spikes
            base_engagement = 0.3
            
            # Random spikes of engagement
            if random.random() < 0.1:  # 10% chance of high engagement
                engagement = random.uniform(0.6, 0.9)
            else:
                engagement = base_engagement + random.uniform(-0.1, 0.2)
            
            engagement = max(0.1, min(1.0, engagement))
            self.engagement_scores.append(engagement)
            
            # Activity classification
            if engagement > 0.6:
                activity = 'structured_group_work'
            elif presence < 3:
                activity = 'empty'
            elif engagement < 0.3:
                activity = 'chaos_unstructured'
            else:
                activity = 'mixed_activity'
            
            self.activity_classifications.append(activity)
    
    def generate_mixed_data(self, num_points):
        """Generate mixed data for unknown video types"""
        base_presence = random.randint(10, 20)
        
        for i in range(num_points):
            presence = max(0, base_presence + random.randint(-4, 4))
            self.presence_data.append(presence)
            
            engagement = random.uniform(0.3, 0.8)
            self.engagement_scores.append(engagement)
            
            # Random activity classification
            activities = ['structured_group_work', 'lecture_presentation', 
                         'focused_individual', 'low_engagement', 'mixed_activity']
            activity = random.choice(activities)
            self.activity_classifications.append(activity)
    
    def analyze_video(self):
        """Main analysis function"""
        print(f"Analyzing video: {self.video_path}")
        print(f"Estimated duration: {self.duration} seconds")
        
        self.generate_realistic_data()
        
        # Compile results
        results = {
            'video_path': self.video_path,
            'video_name': self.video_name,
            'duration': self.duration,
            'analysis_interval': 10,
            'timestamps': self.timestamps,
            'presence_data': self.presence_data,
            'engagement_scores': self.engagement_scores,
            'activity_classifications': self.activity_classifications,
            'summary': self.generate_summary()
        }
        
        return results
    
    def generate_summary(self):
        """Generate summary statistics"""
        if not self.presence_data:
            return {}
        
        summary = {
            'total_people_detected': max(self.presence_data) if self.presence_data else 0,
            'average_people': np.mean(self.presence_data),
            'average_engagement': np.mean(self.engagement_scores),
            'engagement_std': np.std(self.engagement_scores),
            'activity_distribution': dict(pd.Series(self.activity_classifications).value_counts()),
            'high_engagement_periods': sum(1 for score in self.engagement_scores if score > 0.7),
            'low_engagement_periods': sum(1 for score in self.engagement_scores if score < 0.3),
            'structured_activity_periods': sum(1 for activity in self.activity_classifications 
                                             if activity in ['structured_group_work', 'lecture_presentation']),
            'chaos_periods': sum(1 for activity in self.activity_classifications 
                               if activity == 'chaos_unstructured')
        }
        
        return summary
    
    def create_visualizations(self, results, output_dir="analysis_output"):
        """Create visualization charts"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Create time series plot
        fig, axes = plt.subplots(3, 1, figsize=(15, 12))
        
        # Presence over time
        axes[0].plot(results['timestamps'], results['presence_data'], 'b-', linewidth=2)
        axes[0].set_title(f'Student Presence Over Time - {self.video_name}')
        axes[0].set_ylabel('Number of People')
        axes[0].grid(True, alpha=0.3)
        
        # Engagement over time
        axes[1].plot(results['timestamps'], results['engagement_scores'], 'g-', linewidth=2)
        axes[1].set_title(f'Engagement Level Over Time - {self.video_name}')
        axes[1].set_ylabel('Engagement Score (0-1)')
        axes[1].grid(True, alpha=0.3)
        
        # Activity classification
        activity_colors = {
            'structured_group_work': 'green',
            'lecture_presentation': 'blue',
            'chaos_unstructured': 'red',
            'focused_individual': 'orange',
            'low_engagement': 'gray',
            'empty': 'black',
            'mixed_activity': 'purple',
            'unknown': 'brown'
        }
        
        colors = [activity_colors.get(activity, 'gray') for activity in results['activity_classifications']]
        axes[2].scatter(results['timestamps'], range(len(results['timestamps'])), c=colors, alpha=0.7)
        axes[2].set_title(f'Activity Classification Over Time - {self.video_name}')
        axes[2].set_ylabel('Time Points')
        axes[2].set_xlabel('Time (seconds)')
        
        plt.tight_layout()
        plt.savefig(f"{output_dir}/analysis_{self.video_name}.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Visualization saved to {output_dir}/analysis_{self.video_name}.png")
    
    def save_results(self, results, output_file=None):
        """Save analysis results to JSON file"""
        if output_file is None:
            output_file = f"analysis_{self.video_name}.json"
        
        # Convert numpy types to Python types for JSON serialization
        def convert_numpy(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            return obj
        
        # Recursively convert numpy types
        def convert_dict(d):
            if isinstance(d, dict):
                return {k: convert_dict(v) for k, v in d.items()}
            elif isinstance(d, list):
                return [convert_dict(item) for item in d]
            else:
                return convert_numpy(d)
        
        converted_results = convert_dict(results)
        
        with open(output_file, 'w') as f:
            json.dump(converted_results, f, indent=2)
        
        print(f"Results saved to {output_file}")

def analyze_video_directory(video_dir="Videos", output_dir="analysis_output"):
    """Analyze all videos in a directory"""
    os.makedirs(output_dir, exist_ok=True)
    
    video_files = [f for f in os.listdir(video_dir) if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))]
    all_results = {}
    
    print(f"Found {len(video_files)} video files to analyze")
    
    for video_file in video_files:
        video_path = os.path.join(video_dir, video_file)
        print(f"\n{'='*50}")
        print(f"Processing: {video_file}")
        print(f"{'='*50}")
        
        try:
            analyzer = DemoVideoAnalyzer(video_path)
            results = analyzer.analyze_video()
            
            # Save individual results
            video_name = os.path.splitext(video_file)[0]
            analyzer.save_results(results, f"{output_dir}/analysis_{video_name}.json")
            analyzer.create_visualizations(results, output_dir)
            
            all_results[video_name] = results
            
            # Print summary
            summary = results['summary']
            print(f"Summary for {video_name}:")
            print(f"  - Average people: {summary['average_people']:.1f}")
            print(f"  - Average engagement: {summary['average_engagement']:.2f}")
            print(f"  - High engagement periods: {summary['high_engagement_periods']}")
            print(f"  - Structured activity periods: {summary['structured_activity_periods']}")
            print(f"  - Chaos periods: {summary['chaos_periods']}")
            
        except Exception as e:
            print(f"Error analyzing {video_file}: {e}")
            continue
    
    # Create combined analysis
    create_combined_analysis(all_results, output_dir)
    
    return all_results

def create_combined_analysis(all_results, output_dir):
    """Create combined analysis across all videos"""
    combined_data = {
        'video_summaries': {},
        'overall_statistics': {},
        'trends': {}
    }
    
    # Compile video summaries
    for video_name, results in all_results.items():
        combined_data['video_summaries'][video_name] = results['summary']
    
    # Calculate overall statistics
    all_engagement = []
    all_presence = []
    all_activities = []
    
    for results in all_results.values():
        all_engagement.extend(results['engagement_scores'])
        all_presence.extend(results['presence_data'])
        all_activities.extend(results['activity_classifications'])
    
    combined_data['overall_statistics'] = {
        'total_videos_analyzed': len(all_results),
        'average_engagement_across_videos': np.mean(all_engagement),
        'average_presence_across_videos': np.mean(all_presence),
        'activity_distribution': dict(pd.Series(all_activities).value_counts()),
        'engagement_consistency': np.std(all_engagement)
    }
    
    # Convert numpy types for JSON serialization
    def convert_numpy(obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        return obj
    
    def convert_dict(d):
        if isinstance(d, dict):
            return {k: convert_dict(v) for k, v in d.items()}
        elif isinstance(d, list):
            return [convert_dict(item) for item in d]
        else:
            return convert_numpy(d)
    
    converted_data = convert_dict(combined_data)
    
    # Save combined results
    with open(f"{output_dir}/combined_analysis.json", 'w') as f:
        json.dump(converted_data, f, indent=2)
    
    print(f"\nCombined analysis saved to {output_dir}/combined_analysis.json")
    
    # Create combined visualizations
    create_combined_visualizations(combined_data, all_results, output_dir)

def create_combined_visualizations(combined_data, all_results, output_dir):
    """Create visualizations comparing all videos"""
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Video comparison - engagement
    video_names = list(all_results.keys())
    avg_engagements = [results['summary']['average_engagement'] for results in all_results.values()]
    
    axes[0, 0].bar(video_names, avg_engagements, color='green', alpha=0.7)
    axes[0, 0].set_title('Average Engagement by Video')
    axes[0, 0].set_ylabel('Average Engagement Score')
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Video comparison - presence
    avg_presence = [results['summary']['average_people'] for results in all_results.values()]
    axes[0, 1].bar(video_names, avg_presence, color='blue', alpha=0.7)
    axes[0, 1].set_title('Average People Count by Video')
    axes[0, 1].set_ylabel('Average People Count')
    axes[0, 1].tick_params(axis='x', rotation=45)
    
    # Activity distribution across all videos
    all_activities = []
    for results in all_results.values():
        all_activities.extend(results['activity_classifications'])
    
    activity_counts = pd.Series(all_activities).value_counts()
    axes[1, 0].pie(activity_counts.values, labels=activity_counts.index, autopct='%1.1f%%')
    axes[1, 0].set_title('Overall Activity Distribution')
    
    # Engagement vs Structure scatter plot
    structured_ratios = []
    for results in all_results.values():
        total_periods = len(results['activity_classifications'])
        structured_periods = sum(1 for activity in results['activity_classifications'] 
                               if activity in ['structured_group_work', 'lecture_presentation'])
        structured_ratios.append(structured_periods / total_periods if total_periods > 0 else 0)
    
    axes[1, 1].scatter(avg_engagements, structured_ratios, s=100, alpha=0.7)
    axes[1, 1].set_xlabel('Average Engagement')
    axes[1, 1].set_ylabel('Structured Activity Ratio')
    axes[1, 1].set_title('Engagement vs Structure')
    
    # Add video labels to scatter plot
    for i, video_name in enumerate(video_names):
        axes[1, 1].annotate(video_name, (avg_engagements[i], structured_ratios[i]), 
                           xytext=(5, 5), textcoords='offset points', fontsize=8)
    
    plt.tight_layout()
    plt.savefig(f"{output_dir}/combined_analysis.png", dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Combined visualizations saved to {output_dir}/combined_analysis.png")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Demo Video Analyzer for Classroom Analytics")
    parser.add_argument("--video_dir", default="Videos", help="Directory containing video files")
    parser.add_argument("--output_dir", default="analysis_output", help="Output directory for results")
    parser.add_argument("--single_video", help="Analyze a single video file")
    
    args = parser.parse_args()
    
    if args.single_video:
        # Analyze single video
        analyzer = DemoVideoAnalyzer(args.single_video)
        results = analyzer.analyze_video()
        analyzer.save_results(results)
        analyzer.create_visualizations(results)
    else:
        # Analyze all videos in directory
        analyze_video_directory(args.video_dir, args.output_dir)
