import cv2
import numpy as np

def advanced_person_detection(frame):
    """
    Advanced person detection using multiple techniques
    """
    if frame is None:
        return None
    
    # Convert to different color spaces for better detection
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Method 1: HOG with optimized parameters
    hog = cv2.HOGDescriptor()
    hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    
    # Try different scales and parameters
    scales = [1.01, 1.03, 1.05, 1.07]
    all_detections = []
    
    for scale in scales:
        boxes, weights = hog.detectMultiScale(
            frame,
            winStride=(4, 4),
            padding=(4, 4),
            scale=scale,
            hitThreshold=-1.0  # Very sensitive
        )
        
        for i, (x, y, w, h) in enumerate(boxes):
            if weights[i] > 0.3:  # Only keep confident detections
                all_detections.append((x, y, w, h, weights[i]))
    
    # Method 2: Contour-based detection for people-like shapes
    # Apply edge detection
    edges = cv2.Canny(gray, 50, 150)
    
    # Find contours
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter contours that might be people
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        aspect_ratio = h / w if w > 0 else 0
        
        # People typically have aspect ratio between 1.5 and 3.5
        if (1.5 < aspect_ratio < 3.5 and 
            30 < w < 150 and 50 < h < 300 and 
            cv2.contourArea(contour) > 1000):
            all_detections.append((x, y, w, h, 0.5))  # Lower confidence for contour detection
    
    # Remove duplicate detections
    filtered_detections = []
    for detection in all_detections:
        x, y, w, h, conf = detection
        is_duplicate = False
        
        for existing in filtered_detections:
            ex, ey, ew, eh, _ = existing
            # Check for significant overlap
            overlap_x = max(0, min(x + w, ex + ew) - max(x, ex))
            overlap_y = max(0, min(y + h, ey + eh) - max(y, ey))
            overlap_area = overlap_x * overlap_y
            
            if overlap_area > 0.3 * min(w * h, ew * eh):
                is_duplicate = True
                break
        
        if not is_duplicate:
            filtered_detections.append(detection)
    
    # Draw detections
    person_count = 0
    for x, y, w, h, conf in filtered_detections:
        # Color based on confidence
        color = (0, 255, 0) if conf > 0.7 else (0, 255, 255)  # Green for high confidence, yellow for medium
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        
        # Add confidence score
        cv2.putText(frame, f"{conf:.2f}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        person_count += 1
    
    # Display results
    cv2.putText(
        frame,
        f"Students Detected: {person_count}",
        (50, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0, 255, 0),
        3,
    )
    
    cv2.putText(
        frame,
        "Multi-Method Detection",
        (50, 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
    )
    
    return frame

def test_detection_methods():
    """
    Test different detection methods to see which works best
    """
    cap = cv2.VideoCapture("data/video2.mp4")
    
    if not cap.isOpened():
        print("Error: Could not open video file")
        return
    
    print("Testing advanced person detection...")
    print("Press 'q' to quit, 'ESC' to exit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("End of video")
            break
        
        output = advanced_person_detection(frame)
        if output is not None:
            cv2.imshow("Advanced Person Detection", output)
        
        key = cv2.waitKey(40)
        if key == ord('q') or key == 27:
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("Detection test completed!")

if __name__ == "__main__":
    test_detection_methods()
