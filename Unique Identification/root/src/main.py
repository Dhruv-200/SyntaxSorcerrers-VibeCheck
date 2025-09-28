from utils import load_video
import cv2
# Skip cvlib detection to avoid errors
# from detection import detect_objects
import sys
import os

# Use improved student analysis
from improved_student_analysis import ImprovedStudentAnalysis

# Initialize improved student analysis system
analysis = ImprovedStudentAnalysis()

# loading video using the utility function
cap = load_video("data/Lecture1.mp4")

# Check if video opened successfully
if not cap.isOpened():
    print("Error: Could not open video file")
    exit()

print("Starting Improved Student Analysis...")
print("Features:")
print("- Multi-angle face detection")
print("- Improved recognition accuracy") 
print("- Real-time learning")
print("- Comprehensive statistics")
print("\nPress ESC to exit")

frame_count = 0
import time
last_training_time = time.time()

while True:
    ret, frame = cap.read()
    if not ret:
        print("End of video or failed to read frame")
        break
    
    # Process frame with improved analysis
    try:
        output = analysis.process_frame_improved(frame)
        if output is not None:
            cv2.imshow("Improved Student Analysis - Lecture1", output)
        
        # Train recognizer every 5 seconds
        current_time = time.time()
        if current_time - last_training_time > 5 and frame_count > 0:
            if analysis.train_recognizer_improved():
                print(f"Trained recognizer at frame {frame_count}")
            last_training_time = current_time
        
        frame_count += 1
        
    except Exception as e:
        print(f"Analysis failed: {e}")
    
    key = cv2.waitKey(30)
    if key == 27:
        break

# Save final data and show comprehensive summary
analysis.save_student_data()

print("\n" + "="*60)
print("IMPROVED STUDENT ANALYSIS SUMMARY")
print("="*60)

summary = analysis.get_attendance_summary()
print(f"Unique students detected: {summary['unique_students']}")
print(f"Total face detections: {summary['total_detections']}")
print(f"Session duration: {summary['session_duration']}")
print(f"Frames processed: {summary['frames_processed']}")
print(f"Faces detected: {summary['faces_detected']}")
print(f"Detection rate: {summary['detection_rate']:.2%}")

print(f"\nTotal students in database: {len(analysis.students)}")

# Show individual student info
for student_id, student_data in analysis.students.items():
    print(f"Student {student_id}: {student_data['name']}")
    print(f"  - First seen: {student_data['first_seen']}")
    print(f"  - Last seen: {student_data['last_seen']}")
    print(f"  - Recognition count: {student_data['recognition_count']}")
    print(f"  - Face samples: {len(student_data['face_samples'])}")

cap.release()
cv2.destroyAllWindows()
