#!/usr/bin/env python3
"""
Integrated Analysis System
Combines all analysis types for comprehensive student tracking and behavioral insights
"""

import cv2
import os
import time
import json
import pickle
import numpy as np
from datetime import datetime
from src.improved_student_analysis import ImprovedStudentAnalysis
from src.behavioral_analysis import BehavioralAnalyzer
from src.visual_annotations import VisualAnnotationRenderer

class IntegratedAnalysisSystem:
    """Comprehensive system combining all analysis capabilities"""
    
    def __init__(self):
        # Initialize core components
        self.student_analysis = ImprovedStudentAnalysis()
        self.behavior_analyzer = BehavioralAnalyzer()
        self.visual_renderer = VisualAnnotationRenderer()
        
        # Analysis results storage
        self.analysis_results = {}
        self.video_metadata = {}
        self.comprehensive_data = {}
        
        # Performance tracking
        self.processing_stats = {
            'total_frames': 0,
            'processing_time': 0,
            'students_detected': 0,
            'behavioral_insights': 0,
            'accuracy_score': 0
        }
        
        print("🔗 Integrated Analysis System Initialized")
        print("Features:")
        print("✓ Multi-video analysis")
        print("✓ Student detection + behavioral analysis")
        print("✓ Spatial tracking + movement patterns")
        print("✓ Performance metrics + accuracy scoring")
        print("✓ Comprehensive data export")
    
    def analyze_video_comprehensive(self, video_path, analysis_type='comprehensive'):
        """Perform comprehensive analysis on a video"""
        print(f"\n🎬 Starting comprehensive analysis of {video_path}")
        print(f"Analysis type: {analysis_type}")
        
        # Initialize fresh data
        self.student_analysis.reset_student_data()
        
        # Load video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"❌ Error: Could not open video {video_path}")
            return None
        
        # Get video metadata
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        # Store video metadata
        self.video_metadata[video_path] = {
            'fps': fps,
            'total_frames': total_frames,
            'duration': duration,
            'analysis_type': analysis_type,
            'start_time': datetime.now()
        }
        
        print(f"📊 Video info: {total_frames} frames, {fps:.1f} FPS, {duration:.1f}s")
        
        # Processing parameters based on analysis type
        if analysis_type == 'fast':
            skip_frames = 3  # Process every 4th frame
            max_students = 40
        elif analysis_type == 'detailed':
            skip_frames = 1  # Process every frame
            max_students = 50
        else:  # comprehensive
            skip_frames = 2  # Process every 3rd frame
            max_students = 45
        
        # Process video
        frame_count = 0
        processed_frames = 0
        start_time = time.time()
        student_progression = []
        behavioral_insights = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Skip frames for performance
            if frame_count % (skip_frames + 1) != 0:
                continue
            
            processed_frames += 1
            
            try:
                # Process frame with comprehensive analysis
                output_frame = self.process_frame_comprehensive(frame, frame_count)
                
                # Track student progression
                current_students = len(self.student_analysis.students)
                student_progression.append({
                    'frame': frame_count,
                    'students': current_students,
                    'timestamp': frame_count / fps if fps > 0 else 0
                })
                
                # Generate behavioral insights periodically
                if processed_frames % 30 == 0:
                    insight = self.generate_behavioral_insight()
                    if insight:
                        behavioral_insights.append(insight)
                
                # Progress feedback
                if processed_frames % 50 == 0:
                    elapsed = time.time() - start_time
                    progress = (frame_count / total_frames) * 100
                    current_fps = processed_frames / elapsed if elapsed > 0 else 0
                    print(f"📈 Frame {frame_count}/{total_frames} ({progress:.1f}%) - "
                          f"{current_students} students - {current_fps:.1f} FPS")
                
                # Stop if we hit student limit
                if current_students >= max_students:
                    print(f"🎯 Hit student limit ({max_students}), stopping early")
                    break
                    
            except Exception as e:
                print(f"❌ Error on frame {frame_count}: {e}")
                continue
        
        cap.release()
        
        # Calculate final metrics
        total_time = time.time() - start_time
        final_students = len(self.student_analysis.students)
        
        # Generate comprehensive results
        results = self.generate_comprehensive_results(
            video_path, final_students, total_time, processed_frames,
            student_progression, behavioral_insights
        )
        
        # Store results
        self.analysis_results[video_path] = results
        self.comprehensive_data[video_path] = {
            'student_data': self.student_analysis.students,
            'position_data': self.student_analysis.student_positions,
            'behavioral_data': self.student_analysis.student_behavior_data if hasattr(self.student_analysis, 'student_behavior_data') else {},
            'progression': student_progression,
            'insights': behavioral_insights
        }
        
        return results
    
    def process_frame_comprehensive(self, frame, frame_number):
        """Process frame with comprehensive analysis"""
        # Student detection and recognition
        output_frame = self.student_analysis.process_frame_improved(frame)
        
        # Behavioral analysis
        if hasattr(self.student_analysis, 'student_behavior_data'):
            # Update behavioral tracking
            for student_id in self.student_analysis.students:
                if student_id in self.student_analysis.student_positions:
                    position = self.student_analysis.student_positions[student_id][-1] if self.student_analysis.student_positions[student_id] else None
                    if position:
                        # Update behavioral data
                        self.update_behavioral_tracking(student_id, position, frame_number)
        
        return output_frame
    
    def update_behavioral_tracking(self, student_id, position, frame_number):
        """Update behavioral tracking for a student"""
        if not hasattr(self.student_analysis, 'student_behavior_data'):
            self.student_analysis.student_behavior_data = {}
        
        if student_id not in self.student_analysis.student_behavior_data:
            self.student_analysis.student_behavior_data[student_id] = {
                'positions': [],
                'movement_history': [],
                'attention_scores': [],
                'behavior_patterns': [],
                'frame_timestamps': []
            }
        
        # Update position data
        self.student_analysis.student_behavior_data[student_id]['positions'].append(position)
        self.student_analysis.student_behavior_data[student_id]['frame_timestamps'].append(frame_number)
        
        # Calculate movement
        if len(self.student_analysis.student_behavior_data[student_id]['positions']) > 1:
            prev_pos = self.student_analysis.student_behavior_data[student_id]['positions'][-2]
            movement = np.sqrt((position[0] - prev_pos[0])**2 + (position[1] - prev_pos[1])**2)
            self.student_analysis.student_behavior_data[student_id]['movement_history'].append(movement)
        
        # Calculate attention score (simplified)
        attention_score = self.calculate_attention_score(student_id, position)
        self.student_analysis.student_behavior_data[student_id]['attention_scores'].append(attention_score)
        
        # Classify behavior pattern
        behavior = self.classify_behavior_pattern(student_id)
        self.student_analysis.student_behavior_data[student_id]['behavior_patterns'].append(behavior)
    
    def calculate_attention_score(self, student_id, position):
        """Calculate attention score for a student"""
        # Simplified attention calculation based on position stability
        if student_id in self.student_analysis.student_behavior_data:
            positions = self.student_analysis.student_behavior_data[student_id]['positions']
            if len(positions) > 5:
                # Calculate position variance (lower variance = higher attention)
                recent_positions = positions[-5:]
                x_coords = [pos[0] for pos in recent_positions]
                y_coords = [pos[1] for pos in recent_positions]
                x_variance = np.var(x_coords)
                y_variance = np.var(y_coords)
                total_variance = x_variance + y_variance
                
                # Convert variance to attention score (0-1)
                attention = max(0, 1 - (total_variance / 1000))  # Normalize variance
                return min(1.0, attention)
        
        return 0.8  # Default attention score
    
    def classify_behavior_pattern(self, student_id):
        """Classify behavior pattern for a student"""
        if student_id not in self.student_analysis.student_behavior_data:
            return 'unknown'
        
        data = self.student_analysis.student_behavior_data[student_id]
        
        if len(data['movement_history']) < 3:
            return 'unknown'
        
        # Analyze recent movement
        recent_movement = data['movement_history'][-3:]
        avg_movement = np.mean(recent_movement)
        
        # Analyze attention
        if len(data['attention_scores']) > 0:
            recent_attention = data['attention_scores'][-3:]
            avg_attention = np.mean(recent_attention)
        else:
            avg_attention = 0.8
        
        # Classify based on movement and attention
        if avg_movement < 5 and avg_attention > 0.8:
            return 'attentive'
        elif avg_movement > 20:
            return 'restless'
        elif avg_attention < 0.6:
            return 'distracted'
        elif 5 <= avg_movement <= 20:
            return 'fidgety'
        else:
            return 'engaged'
    
    def generate_behavioral_insight(self):
        """Generate behavioral insight from current data"""
        if not hasattr(self.student_analysis, 'student_behavior_data') or not self.student_analysis.student_behavior_data:
            return None
        
        total_students = len(self.student_analysis.student_behavior_data)
        if total_students == 0:
            return None
        
        # Analyze behavior patterns
        behavior_counts = {}
        attention_scores = []
        movement_totals = []
        
        for student_id, data in self.student_analysis.student_behavior_data.items():
            if data['behavior_patterns']:
                behavior = data['behavior_patterns'][-1]
                behavior_counts[behavior] = behavior_counts.get(behavior, 0) + 1
            
            if data['attention_scores']:
                attention_scores.extend(data['attention_scores'][-3:])  # Recent scores
            
            if data['movement_history']:
                movement_totals.extend(data['movement_history'][-3:])  # Recent movement
        
        # Generate insight
        most_common_behavior = max(behavior_counts, key=behavior_counts.get) if behavior_counts else 'unknown'
        avg_attention = np.mean(attention_scores) if attention_scores else 0
        avg_movement = np.mean(movement_totals) if movement_totals else 0
        
        insight = {
            'timestamp': datetime.now(),
            'total_students': total_students,
            'most_common_behavior': most_common_behavior,
            'behavior_distribution': behavior_counts,
            'average_attention': avg_attention,
            'average_movement': avg_movement,
            'engagement_level': self.calculate_engagement_level(avg_attention, avg_movement)
        }
        
        return insight
    
    def calculate_engagement_level(self, attention, movement):
        """Calculate overall engagement level"""
        # High attention + low movement = high engagement
        engagement = (attention * 0.7) + ((1 - min(movement / 50, 1)) * 0.3)
        return min(1.0, max(0.0, engagement))
    
    def generate_comprehensive_results(self, video_path, students_detected, processing_time, 
                                     processed_frames, student_progression, behavioral_insights):
        """Generate comprehensive analysis results"""
        video_name = os.path.basename(video_path)
        
        # Calculate accuracy metrics
        target_students = 36  # Expected classroom size
        accuracy = 100 - (abs(students_detected - target_students) / target_students * 100)
        
        # Calculate performance metrics
        fps = processed_frames / processing_time if processing_time > 0 else 0
        
        # Analyze student progression
        progression_analysis = self.analyze_student_progression(student_progression)
        
        # Analyze behavioral patterns
        behavioral_analysis = self.analyze_behavioral_patterns(behavioral_insights)
        
        # Generate classroom type classification
        classroom_type = self.classify_classroom_type(behavioral_analysis, progression_analysis)
        
        results = {
            'video_path': video_path,
            'video_name': video_name,
            'timestamp': datetime.now().isoformat(),
            'processing_time': processing_time,
            'video_metadata': self.video_metadata[video_path],
            'detection_results': {
                'students_detected': students_detected,
                'target_students': target_students,
                'accuracy_percentage': accuracy,
                'frames_processed': processed_frames,
                'processing_fps': fps
            },
            'progression_analysis': progression_analysis,
            'behavioral_analysis': behavioral_analysis,
            'classroom_classification': classroom_type,
            'performance_metrics': {
                'efficiency_score': self.calculate_efficiency_score(processing_time, students_detected),
                'detection_quality': self.calculate_detection_quality(students_detected, target_students),
                'processing_speed': fps
            }
        }
        
        return results
    
    def analyze_student_progression(self, student_progression):
        """Analyze how student detection progressed over time"""
        if not student_progression:
            return {}
        
        # Calculate progression metrics
        final_count = student_progression[-1]['students'] if student_progression else 0
        max_count = max(entry['students'] for entry in student_progression) if student_progression else 0
        
        # Find detection milestones
        milestones = []
        for entry in student_progression:
            if entry['students'] in [5, 10, 15, 20, 25, 30, 35, 40]:
                milestones.append(entry)
        
        # Calculate detection rate
        total_frames = student_progression[-1]['frame'] if student_progression else 1
        detection_rate = final_count / total_frames if total_frames > 0 else 0
        
        return {
            'final_student_count': final_count,
            'max_student_count': max_count,
            'detection_milestones': milestones,
            'detection_rate': detection_rate,
            'progression_stability': self.calculate_progression_stability(student_progression)
        }
    
    def analyze_behavioral_patterns(self, behavioral_insights):
        """Analyze behavioral patterns from insights"""
        if not behavioral_insights:
            return {'total_insights': 0, 'patterns': {}}
        
        # Aggregate behavior patterns
        all_behaviors = []
        all_attention_scores = []
        all_movement_scores = []
        all_engagement_levels = []
        
        for insight in behavioral_insights:
            all_behaviors.append(insight['most_common_behavior'])
            all_attention_scores.append(insight['average_attention'])
            all_movement_scores.append(insight['average_movement'])
            all_engagement_levels.append(insight['engagement_level'])
        
        # Calculate patterns
        behavior_distribution = {}
        for behavior in all_behaviors:
            behavior_distribution[behavior] = behavior_distribution.get(behavior, 0) + 1
        
        return {
            'total_insights': len(behavioral_insights),
            'most_common_behavior': max(behavior_distribution, key=behavior_distribution.get) if behavior_distribution else 'unknown',
            'behavior_distribution': behavior_distribution,
            'average_attention': np.mean(all_attention_scores) if all_attention_scores else 0,
            'average_movement': np.mean(all_movement_scores) if all_movement_scores else 0,
            'average_engagement': np.mean(all_engagement_levels) if all_engagement_levels else 0,
            'engagement_trend': self.calculate_engagement_trend(all_engagement_levels)
        }
    
    def classify_classroom_type(self, behavioral_analysis, progression_analysis):
        """Classify the type of classroom based on analysis"""
        engagement = behavioral_analysis.get('average_engagement', 0.5)
        movement = behavioral_analysis.get('average_movement', 0)
        behavior = behavioral_analysis.get('most_common_behavior', 'unknown')
        
        # Classification logic
        if engagement > 0.8 and movement < 10:
            return {'type': 'lecture', 'confidence': 0.9, 'description': 'Traditional lecture with high engagement'}
        elif engagement > 0.6 and 10 <= movement <= 30:
            return {'type': 'activity', 'confidence': 0.8, 'description': 'Interactive activity with moderate movement'}
        elif movement > 30 or behavior in ['restless', 'fidgety']:
            return {'type': 'chaos', 'confidence': 0.7, 'description': 'Disruptive or chaotic classroom environment'}
        else:
            return {'type': 'mixed', 'confidence': 0.6, 'description': 'Mixed classroom environment'}
    
    def calculate_efficiency_score(self, processing_time, students_detected):
        """Calculate efficiency score based on processing time and detection"""
        if processing_time == 0 or students_detected == 0:
            return 0
        
        # Higher score for faster processing and more students detected
        time_score = max(0, 1 - (processing_time / 600))  # Penalty for processing > 10 minutes
        detection_score = min(1, students_detected / 40)  # Bonus for detecting more students
        
        return (time_score * 0.6) + (detection_score * 0.4)
    
    def calculate_detection_quality(self, detected, target):
        """Calculate detection quality score"""
        if target == 0:
            return 0
        
        accuracy = 1 - (abs(detected - target) / target)
        return max(0, min(1, accuracy))
    
    def calculate_progression_stability(self, progression):
        """Calculate how stable the student detection progression was"""
        if len(progression) < 2:
            return 0
        
        student_counts = [entry['students'] for entry in progression]
        variance = np.var(student_counts)
        
        # Lower variance = more stable
        stability = max(0, 1 - (variance / 100))
        return stability
    
    def calculate_engagement_trend(self, engagement_levels):
        """Calculate engagement trend over time"""
        if len(engagement_levels) < 2:
            return 'stable'
        
        # Simple trend calculation
        first_half = np.mean(engagement_levels[:len(engagement_levels)//2])
        second_half = np.mean(engagement_levels[len(engagement_levels)//2:])
        
        if second_half > first_half + 0.1:
            return 'increasing'
        elif second_half < first_half - 0.1:
            return 'decreasing'
        else:
            return 'stable'
    
    def export_comprehensive_data(self, output_dir='exports'):
        """Export all comprehensive data"""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Export analysis results
        results_file = os.path.join(output_dir, f'comprehensive_analysis_{timestamp}.json')
        with open(results_file, 'w') as f:
            json.dump(self.analysis_results, f, indent=2, default=str)
        
        # Export detailed data
        data_file = os.path.join(output_dir, f'detailed_data_{timestamp}.pkl')
        with open(data_file, 'wb') as f:
            pickle.dump(self.comprehensive_data, f)
        
        # Export summary report
        summary_file = os.path.join(output_dir, f'analysis_summary_{timestamp}.txt')
        with open(summary_file, 'w') as f:
            f.write(self.generate_summary_report())
        
        print(f"📊 Comprehensive data exported:")
        print(f"  - Analysis results: {results_file}")
        print(f"  - Detailed data: {data_file}")
        print(f"  - Summary report: {summary_file}")
        
        return {
            'results_file': results_file,
            'data_file': data_file,
            'summary_file': summary_file
        }
    
    def generate_summary_report(self):
        """Generate comprehensive summary report"""
        report = f"""
COMPREHENSIVE ANALYSIS SUMMARY
{'='*60}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

VIDEOS ANALYZED: {len(self.analysis_results)}

"""
        
        for video_path, results in self.analysis_results.items():
            video_name = results['video_name']
            detection = results['detection_results']
            behavioral = results['behavioral_analysis']
            classroom = results['classroom_classification']
            
            report += f"""
VIDEO: {video_name}
{'-'*40}
Students Detected: {detection['students_detected']}
Accuracy: {detection['accuracy_percentage']:.1f}%
Processing Time: {results['processing_time']:.1f}s
Classroom Type: {classroom['type'].upper()} ({classroom['confidence']:.1%} confidence)
Most Common Behavior: {behavioral.get('most_common_behavior', 'unknown')}
Average Engagement: {behavioral.get('average_engagement', 0):.1%}
Average Attention: {behavioral.get('average_attention', 0):.1%}

"""
        
        return report

def main():
    """Main function to run integrated analysis"""
    print("🔗 INTEGRATED ANALYSIS SYSTEM")
    print("="*60)
    print("Combining all analysis capabilities for comprehensive insights")
    print("="*60)
    
    # Initialize system
    system = IntegratedAnalysisSystem()
    
    # Available videos
    video_files = [
        "data/Lecture1.mp4",
        "data/Activity2.mp4",
        "data/Choas.mp4"
    ]
    
    # Analyze each video
    for video_path in video_files:
        if os.path.exists(video_path):
            print(f"\n🎬 Analyzing {video_path}...")
            results = system.analyze_video_comprehensive(video_path, 'comprehensive')
            
            if results:
                print(f"✅ Analysis completed for {results['video_name']}")
                print(f"   Students: {results['detection_results']['students_detected']}")
                print(f"   Accuracy: {results['detection_results']['accuracy_percentage']:.1f}%")
                print(f"   Classroom: {results['classroom_classification']['type']}")
            else:
                print(f"❌ Analysis failed for {video_path}")
        else:
            print(f"⚠️  Video not found: {video_path}")
    
    # Export comprehensive data
    print(f"\n📊 Exporting comprehensive data...")
    export_files = system.export_comprehensive_data()
    
    print(f"\n🎉 INTEGRATED ANALYSIS COMPLETE!")
    print(f"All data exported to: {export_files['results_file']}")

if __name__ == "__main__":
    main()
