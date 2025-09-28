#!/usr/bin/env python3
"""
Video Analysis System for Student Presence, Engagement, and Activity Categorization
"""

import cv2
import numpy as np
import os
import json
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict
import pandas as pd
from typing import Dict, List, Tuple, Optional
import argparse

class VideoAnalyzer:
    def __init__(self, video_path: str):
        self.video_path = video_path
        self.cap = cv2.VideoCapture(video_path)
        self.fps = self.cap.get(cv2.CAP_PROP_FPS)
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.duration = self.frame_count / self.fps if self.fps > 0 else 0
        
        # Analysis results
        self.presence_data = []
        self.engagement_scores = []
        self.activity_classifications = []
        self.timestamps = []
        
    def extract_frames(self, interval_seconds: int = 5) -> List[np.ndarray]:
        """Extract frames at specified intervals for analysis"""
        frames = []
        frame_interval = int(self.fps * interval_seconds)
        
        frame_idx = 0
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            if frame_idx % frame_interval == 0:
                frames.append(frame)
                self.timestamps.append(frame_idx / self.fps)
                
            frame_idx += 1
            
        return frames
    
    def detect_people(self, frame: np.ndarray) -> int:
        """Detect number of people in frame using OpenCV's HOG descriptor"""
        try:
            # Initialize HOG descriptor for people detection
            hog = cv2.HOGDescriptor()
            hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
            
            # Detect people in the frame
            boxes, weights = hog.detectMultiScale(frame, winStride=(8, 8), padding=(8, 8), scale=1.05)
            
            return len(boxes)
        except Exception as e:
            print(f"Error in people detection: {e}")
            return 0
    
    def calculate_engagement_score(self, frame: np.ndarray) -> float:
        """Calculate engagement score based on motion and attention patterns"""
        try:
            # Convert to grayscale for motion analysis
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Calculate motion intensity using optical flow
            if hasattr(self, 'prev_gray'):
                flow = cv2.calcOpticalFlowPyrLK(self.prev_gray, gray, None, None)
                motion_magnitude = np.mean(np.sqrt(flow[0][:, 0]**2 + flow[0][:, 1]**2)) if flow[0] is not None else 0
            else:
                motion_magnitude = 0
                
            self.prev_gray = gray.copy()
            
            # Calculate attention score based on face detection and body posture
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            # Engagement score combines motion and attention
            attention_score = min(len(faces) * 0.2, 1.0)  # Normalize to 0-1
            motion_score = min(motion_magnitude / 10.0, 1.0)  # Normalize to 0-1
            
            engagement_score = (attention_score * 0.7 + motion_score * 0.3)
            return engagement_score
            
        except Exception as e:
            print(f"Error calculating engagement score: {e}")
            return 0.5  # Default neutral score
    
    def classify_activity(self, frame: np.ndarray, people_count: int, engagement_score: float) -> str:
        """Classify activity type based on people count, engagement, and visual patterns"""
        try:
            # Convert to HSV for better color analysis
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            
            # Analyze color distribution to detect structured vs chaotic environments
            color_variance = np.var(hsv)
            
            # Activity classification logic
            if people_count == 0:
                return "empty"
            elif people_count < 3:
                if engagement_score > 0.7:
                    return "focused_individual"
                else:
                    return "low_engagement"
            elif people_count >= 3:
                if engagement_score > 0.6 and color_variance < 1000:
                    return "structured_group_work"
                elif engagement_score > 0.4 and color_variance < 2000:
                    return "lecture_presentation"
                elif color_variance > 2000 or engagement_score < 0.3:
                    return "chaos_unstructured"
                else:
                    return "mixed_activity"
            else:
                return "unknown"
                
        except Exception as e:
            print(f"Error classifying activity: {e}")
            return "unknown"
    
    def analyze_video(self, interval_seconds: int = 5) -> Dict:
        """Main analysis function"""
        print(f"Analyzing video: {self.video_path}")
        print(f"Duration: {self.duration:.2f} seconds, FPS: {self.fps}")
        
        frames = self.extract_frames(interval_seconds)
        
        for i, frame in enumerate(frames):
            # Detect people
            people_count = self.detect_people(frame)
            self.presence_data.append(people_count)
            
            # Calculate engagement
            engagement_score = self.calculate_engagement_score(frame)
            self.engagement_scores.append(engagement_score)
            
            # Classify activity
            activity_type = self.classify_activity(frame, people_count, engagement_score)
            self.activity_classifications.append(activity_type)
            
            print(f"Frame {i+1}/{len(frames)}: {people_count} people, engagement: {engagement_score:.2f}, activity: {activity_type}")
        
        # Compile results
        results = {
            'video_path': self.video_path,
            'duration': self.duration,
            'analysis_interval': interval_seconds,
            'timestamps': self.timestamps,
            'presence_data': self.presence_data,
            'engagement_scores': self.engagement_scores,
            'activity_classifications': self.activity_classifications,
            'summary': self.generate_summary()
        }
        
        return results
    
    def generate_summary(self) -> Dict:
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
    
    def create_visualizations(self, results: Dict, output_dir: str = "analysis_output"):
        """Create visualization charts"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Create time series plot
        fig, axes = plt.subplots(3, 1, figsize=(15, 12))
        
        # Presence over time
        axes[0].plot(results['timestamps'], results['presence_data'], 'b-', linewidth=2)
        axes[0].set_title('Student Presence Over Time')
        axes[0].set_ylabel('Number of People')
        axes[0].grid(True, alpha=0.3)
        
        # Engagement over time
        axes[1].plot(results['timestamps'], results['engagement_scores'], 'g-', linewidth=2)
        axes[1].set_title('Engagement Level Over Time')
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
        axes[2].set_title('Activity Classification Over Time')
        axes[2].set_ylabel('Time Points')
        axes[2].set_xlabel('Time (seconds)')
        
        plt.tight_layout()
        plt.savefig(f"{output_dir}/analysis_charts.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # Create summary dashboard
        fig, axes = plt.subplots(2, 2, figsize=(12, 10))
        
        # Engagement distribution
        axes[0, 0].hist(results['engagement_scores'], bins=20, alpha=0.7, color='green')
        axes[0, 0].set_title('Engagement Score Distribution')
        axes[0, 0].set_xlabel('Engagement Score')
        axes[0, 0].set_ylabel('Frequency')
        
        # Activity distribution
        activity_counts = pd.Series(results['activity_classifications']).value_counts()
        axes[0, 1].pie(activity_counts.values, labels=activity_counts.index, autopct='%1.1f%%')
        axes[0, 1].set_title('Activity Type Distribution')
        
        # Presence distribution
        axes[1, 0].hist(results['presence_data'], bins=max(results['presence_data'])+1, alpha=0.7, color='blue')
        axes[1, 0].set_title('People Count Distribution')
        axes[1, 0].set_xlabel('Number of People')
        axes[1, 0].set_ylabel('Frequency')
        
        # Summary metrics
        summary_text = f"""
        Total Duration: {results['duration']:.1f} seconds
        Average People: {results['summary']['average_people']:.1f}
        Average Engagement: {results['summary']['average_engagement']:.2f}
        High Engagement Periods: {results['summary']['high_engagement_periods']}
        Structured Activity: {results['summary']['structured_activity_periods']}
        Chaos Periods: {results['summary']['chaos_periods']}
        """
        axes[1, 1].text(0.1, 0.5, summary_text, transform=axes[1, 1].transAxes, 
                        fontsize=10, verticalalignment='center')
        axes[1, 1].set_title('Summary Statistics')
        axes[1, 1].axis('off')
        
        plt.tight_layout()
        plt.savefig(f"{output_dir}/summary_dashboard.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Visualizations saved to {output_dir}/")
    
    def save_results(self, results: Dict, output_file: str = None):
        """Save analysis results to JSON file"""
        if output_file is None:
            video_name = os.path.splitext(os.path.basename(self.video_path))[0]
            output_file = f"analysis_{video_name}.json"
        
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"Results saved to {output_file}")
    
    def __del__(self):
        """Clean up video capture"""
        if hasattr(self, 'cap'):
            self.cap.release()

def analyze_video_directory(video_dir: str, output_dir: str = "analysis_output"):
    """Analyze all videos in a directory"""
    os.makedirs(output_dir, exist_ok=True)
    
    video_files = [f for f in os.listdir(video_dir) if f.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))]
    all_results = {}
    
    for video_file in video_files:
        video_path = os.path.join(video_dir, video_file)
        print(f"\n{'='*50}")
        print(f"Processing: {video_file}")
        print(f"{'='*50}")
        
        try:
            analyzer = VideoAnalyzer(video_path)
            results = analyzer.analyze_video(interval_seconds=10)  # Analyze every 10 seconds
            
            # Save individual results
            video_name = os.path.splitext(video_file)[0]
            analyzer.save_results(results, f"{output_dir}/analysis_{video_name}.json")
            analyzer.create_visualizations(results, f"{output_dir}/{video_name}")
            
            all_results[video_name] = results
            
        except Exception as e:
            print(f"Error analyzing {video_file}: {e}")
            continue
    
    # Create combined analysis
    create_combined_analysis(all_results, output_dir)
    
    return all_results

def create_combined_analysis(all_results: Dict, output_dir: str):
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
    
    # Save combined results
    with open(f"{output_dir}/combined_analysis.json", 'w') as f:
        json.dump(combined_data, f, indent=2)
    
    print(f"\nCombined analysis saved to {output_dir}/combined_analysis.json")
    
    # Create combined visualizations
    create_combined_visualizations(combined_data, all_results, output_dir)

def create_combined_visualizations(combined_data: Dict, all_results: Dict, output_dir: str):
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
    parser = argparse.ArgumentParser(description="Analyze classroom videos for presence, engagement, and activity")
    parser.add_argument("--video_dir", default="Videos", help="Directory containing video files")
    parser.add_argument("--output_dir", default="analysis_output", help="Output directory for results")
    parser.add_argument("--single_video", help="Analyze a single video file")
    
    args = parser.parse_args()
    
    if args.single_video:
        # Analyze single video
        analyzer = VideoAnalyzer(args.single_video)
        results = analyzer.analyze_video()
        analyzer.save_results(results)
        analyzer.create_visualizations(results)
    else:
        # Analyze all videos in directory
        analyze_video_directory(args.video_dir, args.output_dir)
