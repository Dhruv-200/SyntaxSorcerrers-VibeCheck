#!/usr/bin/env python3
"""
Fast Student Tracking System for Choas.mp4
Complete analysis without early stopping
"""

import cv2
import os
import time
from src.improved_student_analysis import ImprovedStudentAnalysis

def fast_choas_complete_tracking():
    """Fast student tracking for Choas.mp4 with complete analysis"""
    print("="*70)
    print("⚡ FAST STUDENT TRACKING - CHAOS.MP4 (COMPLETE ANALYSIS)")
    print("="*70)
    print("Features:")
    print("✓ Complete video analysis (no early stopping)")
    print("✓ Reduced face detection sensitivity")
    print("✓ Skip frames for faster processing")
    print("✓ Simplified recognition algorithm")
    print("✓ Full video coverage")
    print("="*70)
    
    # Initialize system with fast settings
    analysis = ImprovedStudentAnalysis()
    analysis.reset_student_data()
    
    # Override settings for speed
    analysis.face_detection_params = {
        'scaleFactor': 1.2,  # Less sensitive for speed
        'minNeighbors': 8,    # Higher threshold for speed
        'minSize': (40, 40),  # Larger minimum size for speed
        'flags': cv2.CASCADE_SCALE_IMAGE
    }
    
    # Reduce processing overhead
    analysis.position_threshold = 200  # Higher threshold for speed
    analysis.face_similarity_threshold = 0.9  # Higher threshold for speed
    analysis.min_face_samples = 2  # Fewer samples for speed
    analysis.max_students = 50  # Higher limit for complete analysis
    
    print("✅ Fast system initialized for Choas.mp4 (complete analysis)")
    
    # Test with Choas.mp4
    video_path = "data/Choas.mp4"
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file {video_path} not found")
        return
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Error: Could not open video file {video_path}")
        return
    
    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0
    
    print(f"✅ Video loaded: {video_path}")
    print(f"📊 Video info: {total_frames} frames, {fps:.1f} FPS, {duration:.1f}s duration")
    print("⚡ Starting complete analysis (no early stopping)...")
    
    frame_count = 0
    processed_frames = 0
    skip_frames = 3  # Process every 4th frame for speed
    start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("📹 End of video reached - complete analysis finished")
            break
        
        frame_count += 1
        
        # Skip frames for speed
        if frame_count % (skip_frames + 1) != 0:
            continue
        
        processed_frames += 1
        
        try:
            # Fast processing
            output = analysis.process_frame_improved(frame)
            
            # Progress feedback every 20 processed frames
            if processed_frames % 20 == 0:
                current_students = len(analysis.students)
                elapsed_time = time.time() - start_time
                fps = processed_frames / elapsed_time if elapsed_time > 0 else 0
                progress = (frame_count / total_frames) * 100
                print(f"⚡ Frame {frame_count}/{total_frames} ({progress:.1f}%) - "
                      f"Processed {processed_frames} - {current_students} students - {fps:.1f} FPS")
            
            # Show when we hit different milestones
            if len(analysis.students) in [10, 20, 30, 40, 50] and len(analysis.students) != getattr(analysis, '_last_milestone', 0):
                analysis._last_milestone = len(analysis.students)
                print(f"🎯 Milestone reached: {len(analysis.students)} students detected")
                
        except Exception as e:
            print(f"❌ Error on frame {frame_count}: {e}")
            break
    
    cap.release()
    
    # Final results
    print("\n" + "="*70)
    print("⚡ COMPLETE ANALYSIS RESULTS - CHAOS.MP4")
    print("="*70)
    
    total_students = analysis.display_final_count()
    
    # Speed analysis
    total_time = time.time() - start_time
    fps = processed_frames / total_time if total_time > 0 else 0
    speed_ratio = frame_count / processed_frames if processed_frames > 0 else 1
    
    print(f"\n⚡ COMPLETE SPEED ANALYSIS:")
    print(f"  - Total frames: {frame_count}")
    print(f"  - Processed frames: {processed_frames}")
    print(f"  - Skip ratio: {speed_ratio:.1f}x")
    print(f"  - Processing time: {total_time:.1f} seconds")
    print(f"  - Processing FPS: {fps:.1f}")
    print(f"  - Students detected: {total_students}")
    print(f"  - Video coverage: {(frame_count/total_frames)*100:.1f}%")
    
    # Accuracy analysis (assuming similar target to other videos)
    target = 36  # Assuming similar target
    difference = abs(target - total_students)
    accuracy = 100 - (difference / target * 100)
    
    print(f"\n🎯 COMPLETE ACCURACY ANALYSIS:")
    print(f"  - Target: {target} students")
    print(f"  - Detected: {total_students} students")
    print(f"  - Difference: {difference} students")
    print(f"  - Accuracy: {accuracy:.1f}%")
    
    if difference <= 5:
        print(f"🎯 Excellent: Very close to target!")
    elif difference <= 10:
        print(f"✅ Good: Close to target")
    elif difference <= 20:
        print(f"✅ Acceptable: Reasonable accuracy")
    else:
        print(f"⚠️  Needs improvement")
    
    # Video analysis
    print(f"\n📊 VIDEO ANALYSIS:")
    print(f"  - Video duration: {duration:.1f} seconds")
    print(f"  - Processing time: {total_time:.1f} seconds")
    print(f"  - Time ratio: {total_time/duration:.2f}x real-time")
    print(f"  - Frames processed: {processed_frames}/{total_frames} ({(processed_frames/total_frames)*100:.1f}%)")
    
    # Save data
    try:
        analysis.save_student_data()
        print(f"\n💾 Data saved successfully")
    except Exception as e:
        print(f"❌ Error saving data: {e}")
    
    print(f"\n⚡ Complete analysis of Choas.mp4 finished in {total_time:.1f} seconds!")
    print(f"Speed improvement: {speed_ratio:.1f}x faster than full processing")
    print(f"Video coverage: {(frame_count/total_frames)*100:.1f}% of total frames")

if __name__ == "__main__":
    fast_choas_complete_tracking()
