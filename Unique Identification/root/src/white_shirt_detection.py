import cv2
import numpy as np

def white_shirt_detection(frame):
    """
    Detect students wearing white shirts using color-based detection
    """
    if frame is None:
        return None
    
    # Convert to HSV for better color detection
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    
    # Define range for white color in HSV
    # White has low saturation and high value
    lower_white = np.array([0, 0, 200])      # Lower bound for white
    upper_white = np.array([180, 30, 255])    # Upper bound for white
    
    # Create mask for white regions
    white_mask = cv2.inRange(hsv, lower_white, upper_white)
    
    # Apply morphological operations to clean up the mask
    kernel = np.ones((5, 5), np.uint8)
    white_mask = cv2.morphologyEx(white_mask, cv2.MORPH_CLOSE, kernel)
    white_mask = cv2.morphologyEx(white_mask, cv2.MORPH_OPEN, kernel)
    
    # Find contours of white regions
    contours, _ = cv2.findContours(white_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Filter contours that could be people in white shirts
    person_count = 0
    valid_contours = []
    
    for contour in contours:
        # Get bounding rectangle
        x, y, w, h = cv2.boundingRect(contour)
        area = cv2.contourArea(contour)
        aspect_ratio = h / w if w > 0 else 0
        
        # Filter for person-like shapes
        if (area > 500 and  # Minimum area
            1.2 < aspect_ratio < 4.0 and  # Person-like aspect ratio
            20 < w < 150 and  # Reasonable width
            40 < h < 300):    # Reasonable height
            
            valid_contours.append((x, y, w, h, area))
    
    # Remove overlapping detections
    filtered_contours = []
    for contour in valid_contours:
        x, y, w, h, area = contour
        is_duplicate = False
        
        for existing in filtered_contours:
            ex, ey, ew, eh, _ = existing
            # Check for overlap
            overlap_x = max(0, min(x + w, ex + ew) - max(x, ex))
            overlap_y = max(0, min(y + h, ey + eh) - max(y, ey))
            overlap_area = overlap_x * overlap_y
            
            if overlap_area > 0.3 * min(w * h, ew * eh):
                is_duplicate = True
                break
        
        if not is_duplicate:
            filtered_contours.append(contour)
    
    # Draw bounding boxes around detected white shirt regions
    for x, y, w, h, area in filtered_contours:
        # Draw rectangle
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        # Add label
        cv2.putText(frame, "Student", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        person_count += 1
    
    # Display results
    cv2.putText(
        frame,
        f"Students (White Shirts): {person_count}",
        (50, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.5,
        (0, 255, 0),
        3,
    )
    
    cv2.putText(
        frame,
        "White Shirt Detection",
        (50, 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
    )
    
    # Show the white mask for debugging (optional)
    # cv2.imshow("White Mask", white_mask)
    
    return frame

def enhanced_white_shirt_detection(frame):
    """
    Enhanced detection combining white shirt detection with shape analysis
    """
    if frame is None:
        return None
    
    # Convert to different color spaces
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Multiple white color ranges for better detection
    white_ranges = [
        ([0, 0, 200], [180, 30, 255]),      # Pure white
        ([0, 0, 180], [180, 50, 255]),      # Off-white
        ([0, 0, 160], [180, 70, 255])       # Light colors
    ]
    
    combined_mask = np.zeros(gray.shape, dtype=np.uint8)
    
    for lower, upper in white_ranges:
        lower = np.array(lower)
        upper = np.array(upper)
        mask = cv2.inRange(hsv, lower, upper)
        combined_mask = cv2.bitwise_or(combined_mask, mask)
    
    # Apply morphological operations
    kernel = np.ones((7, 7), np.uint8)
    combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, kernel)
    combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel)
    
    # Find contours
    contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Enhanced filtering
    person_count = 0
    valid_detections = []
    
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        area = cv2.contourArea(contour)
        aspect_ratio = h / w if w > 0 else 0
        
        # More sophisticated filtering
        if (area > 800 and  # Larger minimum area
            1.5 < aspect_ratio < 3.5 and  # Person-like aspect ratio
            30 < w < 200 and  # Reasonable width
            60 < h < 400 and  # Reasonable height
            area / (w * h) > 0.3):  # Contour fills reasonable portion of bounding box
            
            valid_detections.append((x, y, w, h, area))
    
    # Remove overlapping detections
    filtered_detections = []
    for detection in valid_detections:
        x, y, w, h, area = detection
        is_duplicate = False
        
        for existing in filtered_detections:
            ex, ey, ew, eh, _ = existing
            # Check for significant overlap
            overlap_x = max(0, min(x + w, ex + ew) - max(x, ex))
            overlap_y = max(0, min(y + h, ey + eh) - max(y, ey))
            overlap_area = overlap_x * overlap_y
            
            if overlap_area > 0.4 * min(w * h, ew * eh):
                is_duplicate = True
                break
        
        if not is_duplicate:
            filtered_detections.append(detection)
    
    # Draw results
    for x, y, w, h, area in filtered_detections:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)
        cv2.putText(frame, "Student", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        person_count += 1
    
    # Display results
    cv2.putText(
        frame,
        f"Students: {person_count}",
        (50, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.8,
        (0, 255, 0),
        4,
    )
    
    cv2.putText(
        frame,
        "White Shirt Detection Active",
        (50, 100),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2,
    )
    
    return frame

def test_white_shirt_detection():
    """
    Test white shirt detection
    """
    cap = cv2.VideoCapture("data/Lecture1.mp4")
    
    if not cap.isOpened():
        print("Error: Could not open video file")
        return
    
    print("Testing white shirt detection...")
    print("Press 'q' to quit, 'ESC' to exit")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("End of video")
            break
        
        output = enhanced_white_shirt_detection(frame)
        if output is not None:
            cv2.imshow("White Shirt Detection", output)
        
        key = cv2.waitKey(40)
        if key == ord('q') or key == 27:
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("White shirt detection test completed!")

if __name__ == "__main__":
    test_white_shirt_detection()
