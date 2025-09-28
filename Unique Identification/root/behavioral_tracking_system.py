#!/usr/bin/env python3
"""
Behavioral Tracking System
Analyzes individual student behavioral patterns and displays visual annotations
"""

import cv2
import os
import time
import numpy as np
from datetime import datetime
from src.improved_student_analysis import ImprovedStudentAnalysis
from src.behavioral_analysis import BehavioralAnalyzer
from src.visual_annotations import VisualAnnotationRenderer

class BehavioralTrackingSystem:
    """Main system for behavioral analysis and visual annotation"""
    
    def __init__(self):
        # Initialize core components
        self.student_analysis = ImprovedStudentAnalysis()
        self.behavior_analyzer = BehavioralAnalyzer()
        self.visual_renderer = VisualAnnotationRenderer()
        
        # Optimize detection parameters for better student identification
        self.optimize_detection_parameters()
        
        # Behavioral tracking data
        self.student_behavior_data = {}
        self.frame_number = 0
        self.last_behavior_update = 0
        self.behavior_update_interval = 5  # Update behavior every 5 frames
        
        # Display settings
        self.show_annotations = True
        self.show_summary_panel = True
        self.show_heatmap = True
        self.show_timeline = True
        self.annotation_mode = 'all'  # 'all', 'selected', 'none'
        
        # Performance tracking
        self.processing_times = []
        self.fps_counter = 0
        self.fps_start_time = time.time()
    
    def optimize_detection_parameters(self):
        """Optimize detection parameters for better student identification"""
        # More sensitive face detection
        self.student_analysis.face_detection_params = {
            'scaleFactor': 1.05,  # More sensitive detection
            'minNeighbors': 3,    # Lower threshold for detection
            'minSize': (20, 20),  # Smaller minimum size
            'flags': cv2.CASCADE_SCALE_IMAGE
        }
        
        # Improved recognition parameters
        self.student_analysis.face_similarity_threshold = 0.7  # Lower threshold for better matching
        self.student_analysis.min_face_samples = 3  # Fewer samples needed
        self.student_analysis.recognition_confidence_threshold = 50  # Higher confidence threshold
        self.student_analysis.max_students = 50  # Increase student limit
        self.student_analysis.position_threshold = 120  # Lower position threshold for better tracking
        
        print("🔧 Detection parameters optimized for better student identification")
        
        print("🧠 Behavioral Tracking System Initialized")
        print("Features:")
        print("✓ Individual student behavior analysis")
        print("✓ Real-time visual annotations")
        print("✓ Behavioral pattern recognition")
        print("✓ Attention and movement tracking")
        print("✓ Interactive summary panels")
    
    def initialize_student_behavior(self, student_id):
        """Initialize behavioral tracking for a new student"""
        if student_id not in self.student_behavior_data:
            self.student_behavior_data[student_id] = self.behavior_analyzer.initialize_student_behavior(student_id)
            print(f"📊 Initialized behavior tracking for {student_id}")
    
    def update_student_behavior(self, student_id, position, face_size, face_angle):
        """Update behavioral data for a student"""
        if student_id not in self.student_behavior_data:
            self.initialize_student_behavior(student_id)
        
        behavior_data = self.student_behavior_data[student_id]
        
        # Update behavior data
        updated_behavior = self.behavior_analyzer.update_student_behavior(
            student_id, behavior_data, position, face_size, face_angle, self.frame_number
        )
        
        self.student_behavior_data[student_id] = updated_behavior
    
    def process_frame_with_behavior(self, frame):
        """Process frame with behavioral analysis and visual annotations"""
        start_time = time.time()
        
        # Process frame with existing student analysis
        processed_frame = self.student_analysis.process_frame_improved(frame)
        
        # Get current student positions and data
        current_students = set()
        student_positions = {}
        face_data = {}
        
        # Extract face data from the processed frame
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces, _ = self.student_analysis.detect_faces_improved(frame)
        
        # Enhanced face processing for better detection
        for (x, y, w, h, face_type) in faces:
            # Calculate face center and size
            face_center = (x + w // 2, y + h // 2)
            face_size = max(w, h)
            
            # Estimate face angle (simplified)
            face_angle = 0  # Could be enhanced with more sophisticated angle detection
            
            # Recognize student with improved parameters
            face_roi = gray[y:y+h, x:x+w]
            student_info, confidence = self.student_analysis.recognize_student_improved(
                face_roi, face_roi, face_center
            )
            
            if student_info:
                student_id = student_info['id']
                current_students.add(student_id)
                student_positions[student_id] = face_center
                
                # Update behavioral data
                self.update_student_behavior(student_id, face_center, face_size, face_angle)
                
                # Store face data for annotations
                face_data[student_id] = {
                    'position': face_center,
                    'size': face_size,
                    'angle': face_angle,
                    'confidence': confidence
                }
        
        # Additional processing: Check for students that might have been missed
        # by looking at existing student positions and trying to re-identify them
        for student_id, student_data in self.student_analysis.students.items():
            if student_id not in current_students and student_id in self.student_analysis.student_positions:
                position_history = self.student_analysis.student_positions[student_id]
                if position_history:
                    last_position = position_history[-1]
                    # Try to find this student in current frame
                    for (x, y, w, h, face_type) in faces:
                        face_center = (x + w // 2, y + h // 2)
                        distance = np.sqrt((face_center[0] - last_position[0])**2 + 
                                         (face_center[1] - last_position[1])**2)
                        
                        if distance < self.student_analysis.position_threshold:
                            # This might be the same student
                            current_students.add(student_id)
                            student_positions[student_id] = face_center
                            
                            # Update behavioral data
                            face_size = max(w, h)
                            self.update_student_behavior(student_id, face_center, face_size, 0)
                            
                            # Store face data
                            face_data[student_id] = {
                                'position': face_center,
                                'size': face_size,
                                'angle': 0,
                                'confidence': 80  # Medium confidence for position-based match
                            }
                            break
        
        # Update behavior patterns periodically
        if self.frame_number - self.last_behavior_update >= self.behavior_update_interval:
            self.last_behavior_update = self.frame_number
        
        # Apply visual annotations
        if self.show_annotations:
            processed_frame = self.apply_visual_annotations(
                processed_frame, student_positions, face_data
            )
        
        # Add summary panel
        if self.show_summary_panel:
            behavior_summary = self.behavior_analyzer.get_behavior_summary(self.student_behavior_data)
            processed_frame = self.visual_renderer.draw_behavior_summary_panel(
                processed_frame, behavior_summary, self.frame_number
            )
        
        # Add heatmap overlay
        if self.show_heatmap:
            processed_frame = self.visual_renderer.draw_behavior_heatmap(
                processed_frame, student_positions, self.student_behavior_data
            )
        
        # Add attention timeline
        if self.show_timeline:
            processed_frame = self.visual_renderer.draw_attention_timeline(
                processed_frame, self.student_behavior_data, self.frame_number
            )
        
        # Update performance metrics
        processing_time = time.time() - start_time
        self.processing_times.append(processing_time)
        if len(self.processing_times) > 100:
            self.processing_times.pop(0)
        
        # Update FPS counter
        self.fps_counter += 1
        if self.fps_counter % 30 == 0:
            current_time = time.time()
            fps = 30 / (current_time - self.fps_start_time)
            self.fps_start_time = current_time
            print(f"📊 Frame {self.frame_number}: {len(current_students)} students, "
                  f"FPS: {fps:.1f}, Processing: {processing_time*1000:.1f}ms")
            
            # Show detection progress
            total_detected = len(self.student_analysis.students)
            print(f"🎯 Total students detected so far: {total_detected}")
            
            # Show behavior summary
            if self.student_behavior_data:
                behavior_summary = self.behavior_analyzer.get_behavior_summary(self.student_behavior_data)
                print(f"🧠 Behavior analysis: {behavior_summary['total_students']} students tracked")
        
        self.frame_number += 1
        return processed_frame
    
    def apply_visual_annotations(self, frame, student_positions, face_data):
        """Apply visual annotations to the frame"""
        annotations_to_show = []
        
        # Determine which annotations to show based on mode
        if self.annotation_mode == 'all':
            annotations_to_show = list(student_positions.keys())
        elif self.annotation_mode == 'selected':
            # Show only students with interesting behaviors
            for student_id in student_positions.keys():
                if student_id in self.student_behavior_data:
                    behavior = self.student_behavior_data[student_id].get('current_behavior', 'unknown')
                    if behavior in ['distracted', 'restless', 'fidgety']:
                        annotations_to_show.append(student_id)
        
        # Draw annotations for selected students
        for student_id in annotations_to_show:
            if student_id in self.student_behavior_data and student_id in face_data:
                behavior_data = self.student_behavior_data[student_id]
                face_info = face_data[student_id]
                
                # Generate annotation
                annotation = self.behavior_analyzer.get_behavior_annotation(
                    student_id, behavior_data, face_info['position']
                )
                
                if annotation:
                    frame = self.visual_renderer.draw_behavior_annotation(
                        frame, annotation, self.frame_number
                    )
        
        return frame
    
    def toggle_annotation_mode(self):
        """Toggle between annotation display modes"""
        modes = ['all', 'selected', 'none']
        current_index = modes.index(self.annotation_mode)
        next_index = (current_index + 1) % len(modes)
        self.annotation_mode = modes[next_index]
        
        mode_descriptions = {
            'all': 'Show all student annotations',
            'selected': 'Show only interesting behaviors',
            'none': 'Hide all annotations'
        }
        
        print(f"🔄 Annotation mode: {mode_descriptions[self.annotation_mode]}")
        return self.annotation_mode
    
    def toggle_display_features(self):
        """Toggle display features"""
        self.show_annotations = not self.show_annotations
        self.show_summary_panel = not self.show_summary_panel
        self.show_heatmap = not self.show_heatmap
        self.show_timeline = not self.show_timeline
        
        print(f"🔄 Display features: Annotations={self.show_annotations}, "
              f"Summary={self.show_summary_panel}, Heatmap={self.show_heatmap}, "
              f"Timeline={self.show_timeline}")
    
    def get_behavior_report(self):
        """Generate comprehensive behavior report"""
        if not self.student_behavior_data:
            return "No behavioral data available"
        
        behavior_summary = self.behavior_analyzer.get_behavior_summary(self.student_behavior_data)
        
        report = f"""
🧠 BEHAVIORAL ANALYSIS REPORT
{'='*50}
Total Students Analyzed: {behavior_summary['total_students']}
Most Common Behavior: {behavior_summary['most_common_behavior']}

Behavior Distribution:
"""
        
        for behavior, count in behavior_summary['behavior_counts'].items():
            percentage = behavior_summary['behavior_percentages'][behavior]
            report += f"  {behavior}: {count} students ({percentage:.1f}%)\n"
        
        # Individual student details
        report += "\nIndividual Student Analysis:\n"
        for student_id, behavior_data in self.student_behavior_data.items():
            behavior = behavior_data.get('current_behavior', 'unknown')
            confidence = behavior_data.get('behavior_confidence', 0.0)
            attention = behavior_data.get('average_attention_score', 0.0)
            movement = behavior_data.get('total_movement', 0.0)
            
            report += f"  {student_id}: {behavior} (conf: {confidence:.2f}, " \
                     f"attention: {attention:.2f}, movement: {movement:.1f}px)\n"
        
        return report
    
    def save_behavior_data(self):
        """Save behavioral data to file"""
        import pickle
        
        data = {
            'student_behavior_data': self.student_behavior_data,
            'frame_number': self.frame_number,
            'processing_times': self.processing_times,
            'timestamp': datetime.now()
        }
        
        filename = f"behavioral_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
        with open(filename, 'wb') as f:
            pickle.dump(data, f)
        
        print(f"💾 Behavioral data saved to {filename}")
        return filename

def main():
    """Main function to run behavioral tracking system"""
    print("="*70)
    print("🧠 BEHAVIORAL TRACKING SYSTEM")
    print("="*70)
    print("Analyzing individual student behavioral patterns...")
    print("="*70)
    
    # Initialize system
    system = BehavioralTrackingSystem()
    
    # Load video
    video_path = "data/Lecture1.mp4"
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file {video_path} not found")
        return
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print("❌ Error: Could not open video file")
        return
    
    print(f"✅ Video loaded: {video_path}")
    print("\nControls:")
    print("  ESC - Exit")
    print("  SPACE - Toggle annotation mode")
    print("  'd' - Toggle display features")
    print("  'r' - Generate behavior report")
    print("  's' - Save behavioral data")
    print("\nStarting behavioral analysis...")
    
    frame_count = 0
    start_time = time.time()
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("📹 End of video reached")
                break
            
            # Process frame with behavioral analysis
            output_frame = system.process_frame_with_behavior(frame)
            
            # Display frame
            cv2.imshow("Behavioral Tracking System", output_frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == 27:  # ESC
                break
            elif key == ord(' '):  # SPACE
                system.toggle_annotation_mode()
            elif key == ord('d'):  # 'd'
                system.toggle_display_features()
            elif key == ord('r'):  # 'r'
                report = system.get_behavior_report()
                print(report)
            elif key == ord('s'):  # 's'
                system.save_behavior_data()
            
            frame_count += 1
            
            # Limit processing for demo
            if frame_count >= 1000:
                print("🎯 Reached frame limit (1000), stopping...")
                break
    
    except KeyboardInterrupt:
        print("\n⏹️  Processing interrupted by user")
    
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        
        # Final report
        processing_time = time.time() - start_time
        avg_fps = frame_count / processing_time if processing_time > 0 else 0
        
        print(f"\n{'='*70}")
        print("📊 BEHAVIORAL ANALYSIS COMPLETE")
        print(f"{'='*70}")
        print(f"Frames processed: {frame_count}")
        print(f"Processing time: {processing_time:.1f} seconds")
        print(f"Average FPS: {avg_fps:.1f}")
        print(f"Students analyzed: {len(system.student_behavior_data)}")
        
        # Generate final report
        final_report = system.get_behavior_report()
        print(final_report)
        
        # Save final data
        system.save_behavior_data()
        
        print("✅ Behavioral tracking system completed successfully!")

if __name__ == "__main__":
    main()
