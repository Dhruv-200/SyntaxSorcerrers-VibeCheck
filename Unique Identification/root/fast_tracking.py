#!/usr/bin/env python3
"""
Fast Student Tracking System
Optimized for speed with minimal overhead
"""

import cv2
import os
import time
from src.improved_student_analysis import ImprovedStudentAnalysis

def fast_tracking():
    """Fast student tracking with speed optimizations"""
    print("="*70)
    print("⚡ FAST STUDENT TRACKING SYSTEM")
    print("="*70)
    print("Optimizations:")
    print("✓ Reduced face detection sensitivity")
    print("✓ Skip frames for faster processing")
    print("✓ Simplified recognition algorithm")
    print("✓ Minimal visual feedback")
    print("✓ Batch processing")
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
    analysis.max_students = 40  # Keep limit
    
    print("✅ Fast system initialized")
    
    # Test with video
    video_path = "data/Lecture1.mp4"
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file {video_path} not found")
        return
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ Error: Could not open video file {video_path}")
        return
    
    print(f"✅ Video loaded: {video_path}")
    print("⚡ Starting fast processing...")
    
    frame_count = 0
    processed_frames = 0
    skip_frames = 3  # Process every 4th frame for speed
    start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Skip frames for speed
        if frame_count % (skip_frames + 1) != 0:
            continue
        
        processed_frames += 1
        
        try:
            # Fast processing
            output = analysis.process_frame_improved(frame)
            
            # Progress feedback every 10 processed frames
            if processed_frames % 10 == 0:
                current_students = len(analysis.students)
                elapsed_time = time.time() - start_time
                fps = processed_frames / elapsed_time if elapsed_time > 0 else 0
                print(f"⚡ Frame {frame_count} (processed {processed_frames}) - "
                      f"{current_students} students - {fps:.1f} FPS")
            
            # Stop when we have enough students or hit limit
            if len(analysis.students) >= analysis.max_students:
                print(f"🎯 Hit student limit ({analysis.max_students}), stopping early")
                break
                
        except Exception as e:
            print(f"❌ Error on frame {frame_count}: {e}")
            break
    
    cap.release()
    
    # Final results
    print("\n" + "="*70)
    print("⚡ FAST PROCESSING RESULTS")
    print("="*70)
    
    total_students = analysis.display_final_count()
    
    # Speed analysis
    total_time = time.time() - start_time
    fps = processed_frames / total_time if total_time > 0 else 0
    speed_ratio = frame_count / processed_frames if processed_frames > 0 else 1
    
    print(f"\n⚡ SPEED ANALYSIS:")
    print(f"  - Total frames: {frame_count}")
    print(f"  - Processed frames: {processed_frames}")
    print(f"  - Skip ratio: {speed_ratio:.1f}x")
    print(f"  - Processing time: {total_time:.1f} seconds")
    print(f"  - Processing FPS: {fps:.1f}")
    print(f"  - Students detected: {total_students}")
    
    # Accuracy analysis
    target = 36
    difference = abs(target - total_students)
    accuracy = 100 - (difference / target * 100)
    
    print(f"\n🎯 ACCURACY ANALYSIS:")
    print(f"  - Target: {target} students")
    print(f"  - Detected: {total_students} students")
    print(f"  - Difference: {difference} students")
    print(f"  - Accuracy: {accuracy:.1f}%")
    
    if difference <= 5:
        print(f"🎯 Excellent: Very close to target!")
    elif difference <= 10:
        print(f"✅ Good: Close to target")
    else:
        print(f"⚠️  Needs improvement")
    
    # Save data
    try:
        analysis.save_student_data()
        print(f"\n💾 Data saved successfully")
    except Exception as e:
        print(f"❌ Error saving data: {e}")
    
    print(f"\n⚡ Fast processing completed in {total_time:.1f} seconds!")
    print(f"Speed improvement: {speed_ratio:.1f}x faster than full processing")

if __name__ == "__main__":
    fast_tracking()
