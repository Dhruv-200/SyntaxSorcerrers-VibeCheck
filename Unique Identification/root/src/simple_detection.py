import cv2
import numpy as np

def simple_person_detection(frame):
    """
    Enhanced person detection using multiple methods and optimized parameters
    """
    if frame is None:
        return None
    
    # Initialize HOG descriptor for person detection
    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    
    # Try multiple detection parameters for better results
    person_count = 0
    all_boxes = []
    
    # Method 1: Standard detection
    boxes1, weights1 = hog.detectMultiScale(
        frame, 
        winStride=(4, 4),  # Smaller stride for better detection
        padding=(4, 4), 
        scale=1.03,  # Smaller scale for more sensitive detection
        hitThreshold=0.0  # Lower threshold
    )
    
    # Method 2: More sensitive detection
    boxes2, weights2 = hog.detectMultiScale(
        frame, 
        winStride=(8, 8),
        padding=(8, 8), 
        scale=1.05,
        hitThreshold=-0.5  # Even lower threshold
    )
    
    # Combine results and remove duplicates
    all_boxes.extend(boxes1)
    all_boxes.extend(boxes2)
    
    # Remove overlapping detections
    filtered_boxes = []
    for box in all_boxes:
        x, y, w, h = box
        is_duplicate = False
        
        for existing_box in filtered_boxes:
            ex, ey, ew, eh = existing_box
            # Check for overlap
            if (x < ex + ew and x + w > ex and y < ey + eh and y + h > ey):
                is_duplicate = True
                break
        
        if not is_duplicate:
            filtered_boxes.append(box)
    
    # Draw bounding boxes
    for (x, y, w, h) in filtered_boxes:
        # Only draw boxes for reasonable sizes (filter out very small/large detections)
        if 30 < w < 200 and 50 < h < 300:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            person_count += 1
    
    # Add person count text with better visibility
    cv2.putText(
        frame,
        f"Students: {person_count}",
        (50, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0, 255, 0),  # Green color
        3,
    )
    
    # Add detection info
    cv2.putText(
        frame,
        "HOG Detection Active",
        (50, 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
    )
    
    return frame

if __name__ == "__main__":
    # Test the simple detection
    cap = cv2.VideoCapture("data/video2.mp4")
    
    if not cap.isOpened():
        print("Error: Could not open video file")
        exit()
    
    print("Starting simple person detection...")
    print("Press 'q' to quit, 'ESC' to exit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("End of video")
            break
        
        output = simple_person_detection(frame)
        if output is not None:
            cv2.imshow("Simple Person Detection", output)
        
        key = cv2.waitKey(40)
        if key == ord('q') or key == 27:  # 'q' or ESC
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("Detection completed!")
