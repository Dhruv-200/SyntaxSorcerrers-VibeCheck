import cv2
import numpy as np
from datetime import datetime
import math

class VisualAnnotationRenderer:
    """Renders visual annotations for student behavioral patterns"""
    
    def __init__(self):
        # Visual styling parameters
        self.annotation_font = cv2.FONT_HERSHEY_SIMPLEX
        self.annotation_font_scale = 0.6
        self.annotation_thickness = 2
        self.annotation_line_type = cv2.LINE_AA
        
        # Color schemes
        self.colors = {
            'background': (0, 0, 0),
            'text': (255, 255, 255),
            'border': (100, 100, 100),
            'highlight': (255, 255, 0),
            'success': (0, 255, 0),
            'warning': (0, 255, 255),
            'error': (0, 0, 255)
        }
        
        # Layout parameters
        self.panel_width = 300
        self.panel_height = 200
        self.margin = 10
        self.line_height = 25
        self.icon_size = 30
        
        # Animation parameters
        self.pulse_speed = 0.1
        self.glow_intensity = 0.3
    
    def draw_behavior_annotation(self, frame, annotation, frame_number):
        """Draw comprehensive behavioral annotation for a student"""
        if not annotation:
            return frame
        
        student_id = annotation['student_id']
        behavior = annotation['behavior']
        description = annotation['description']
        icon = annotation['icon']
        color = annotation['color']
        confidence = annotation['confidence']
        position = annotation['position']
        attention_score = annotation['attention_score']
        movement_total = annotation['movement_total']
        
        # Calculate annotation position
        x, y = position
        annotation_x = max(10, x - 150)
        annotation_y = max(10, y - 120)
        
        # Create annotation panel background
        panel_bg = self.create_annotation_panel(
            annotation_x, annotation_y, 
            self.panel_width, self.panel_height,
            color, confidence
        )
        
        # Overlay panel on frame
        frame = self.overlay_panel(frame, panel_bg, annotation_x, annotation_y)
        
        # Draw behavior icon with animation
        icon_x = annotation_x + 15
        icon_y = annotation_y + 25
        frame = self.draw_animated_icon(frame, icon, icon_x, icon_y, color, frame_number)
        
        # Draw student ID
        id_text = f"ID: {student_id}"
        cv2.putText(frame, id_text, (annotation_x + 60, annotation_y + 30), 
                   self.annotation_font, 0.7, self.colors['text'], 2)
        
        # Draw behavior description
        behavior_text = f"Behavior: {description}"
        cv2.putText(frame, behavior_text, (annotation_x + 15, annotation_y + 60), 
                   self.annotation_font, 0.5, color, 2)
        
        # Draw confidence bar
        confidence_x = annotation_x + 15
        confidence_y = annotation_y + 80
        frame = self.draw_confidence_bar(frame, confidence_x, confidence_y, confidence, color)
        
        # Draw attention score
        attention_text = f"Attention: {attention_score:.2f}"
        cv2.putText(frame, attention_text, (annotation_x + 15, annotation_y + 110), 
                   self.annotation_font, 0.4, self.colors['text'], 1)
        
        # Draw movement indicator
        movement_text = f"Movement: {movement_total:.1f}px"
        cv2.putText(frame, movement_text, (annotation_x + 15, annotation_y + 130), 
                   self.annotation_font, 0.4, self.colors['text'], 1)
        
        # Draw behavior trend arrow
        trend_x = annotation_x + 200
        trend_y = annotation_y + 30
        frame = self.draw_behavior_trend(frame, trend_x, trend_y, behavior, color)
        
        # Draw connection line to student
        cv2.line(frame, (x, y), (annotation_x + self.panel_width//2, annotation_y + self.panel_height), 
                color, 2)
        
        return frame
    
    def create_annotation_panel(self, x, y, width, height, color, confidence):
        """Create annotation panel background with effects"""
        # Create panel with rounded corners
        panel = np.zeros((height, width, 3), dtype=np.uint8)
        
        # Base color with transparency effect
        base_color = [int(c * 0.3) for c in color]
        panel[:] = base_color
        
        # Add border
        cv2.rectangle(panel, (0, 0), (width-1, height-1), color, 2)
        
        # Add confidence-based glow effect
        if confidence > 0.8:
            # High confidence - add glow
            glow_color = [int(c * 0.5) for c in color]
            cv2.rectangle(panel, (2, 2), (width-3, height-3), glow_color, 1)
        
        # Add subtle gradient effect
        for i in range(height):
            alpha = 1.0 - (i / height) * 0.3
            panel[i, :] = [int(c * alpha) for c in base_color]
        
        return panel
    
    def overlay_panel(self, frame, panel, x, y):
        """Overlay annotation panel on frame with proper blending"""
        h, w = panel.shape[:2]
        frame_h, frame_w = frame.shape[:2]
        
        # Ensure panel fits within frame
        if x + w > frame_w:
            x = frame_w - w
        if y + h > frame_h:
            y = frame_h - h
        if x < 0:
            x = 0
        if y < 0:
            y = 0
        
        # Create mask for blending
        mask = panel > 0
        mask = mask.astype(np.uint8) * 255
        
        # Blend panel with frame
        roi = frame[y:y+h, x:x+w]
        blended = cv2.addWeighted(roi, 0.7, panel, 0.3, 0)
        frame[y:y+h, x:x+w] = blended
        
        return frame
    
    def draw_animated_icon(self, frame, icon, x, y, color, frame_number):
        """Draw animated behavior icon"""
        # Simple animation based on frame number
        pulse = 1.0 + 0.2 * math.sin(frame_number * self.pulse_speed)
        size = int(self.icon_size * pulse)
        
        # Draw icon background circle
        cv2.circle(frame, (x + size//2, y + size//2), size//2, color, -1)
        cv2.circle(frame, (x + size//2, y + size//2), size//2, self.colors['text'], 2)
        
        # Draw icon text (simplified representation)
        icon_text = icon
        text_size = cv2.getTextSize(icon_text, self.annotation_font, 0.8, 2)[0]
        text_x = x + (size - text_size[0]) // 2
        text_y = y + (size + text_size[1]) // 2
        
        cv2.putText(frame, icon_text, (text_x, text_y), 
                   self.annotation_font, 0.8, self.colors['text'], 2)
        
        return frame
    
    def draw_confidence_bar(self, frame, x, y, confidence, color):
        """Draw confidence level bar"""
        bar_width = 200
        bar_height = 15
        
        # Background bar
        cv2.rectangle(frame, (x, y), (x + bar_width, y + bar_height), 
                     self.colors['border'], -1)
        
        # Confidence bar
        confidence_width = int(bar_width * confidence)
        cv2.rectangle(frame, (x, y), (x + confidence_width, y + bar_height), 
                     color, -1)
        
        # Confidence text
        confidence_text = f"{confidence:.1%}"
        cv2.putText(frame, confidence_text, (x + bar_width + 10, y + bar_height), 
                   self.annotation_font, 0.4, self.colors['text'], 1)
        
        return frame
    
    def draw_behavior_trend(self, frame, x, y, behavior, color):
        """Draw behavior trend indicator"""
        # Define trend arrows based on behavior
        trend_arrows = {
            'attentive': '↑',
            'distracted': '↓',
            'fidgety': '↗',
            'restless': '↘',
            'sleeping': '↓',
            'talking': '↗',
            'writing': '→',
            'phone_use': '↓',
            'engaged': '↑',
            'confused': '↔',
            'bored': '→',
            'absent': '→',
            'reading': '→',
            'listening': '↑',
            'thinking': '↔',
            'nodding': '↑',
            'shaking_head': '↔',
            'laughing': '↗',
            'yawning': '↓',
            'stretching': '↗',
            'whispering': '→',
            'doodling': '→',
            'looking_around': '↔',
            'checking_time': '↓',
            'eating': '→',
            'packing': '↓',
            'raising_hand': '↑',
            'leaning_forward': '↑',
            'leaning_back': '↓',
            'turning_around': '↔',
            'taking_notes': '→',
            'standing': '↑',
            'sitting': '→',
            'walking': '↗',
            'running': '↗',
            'jumping': '↑',
            'crouching': '↓',
            'leaning': '↔',
            'pointing': '→',
            'clapping': '↗',
            'waving': '↗',
            'thumbs_up': '↑',
            'thumbs_down': '↓',
            'shrugging': '↔',
            'face_palm': '↓',
            'celebrating': '↑',
            'meditating': '→',
            'dancing': '↗',
            'exercising': '↗',
            'praying': '→'
        }
        
        arrow = trend_arrows.get(behavior, '→')
        
        # Draw trend arrow
        cv2.putText(frame, arrow, (x, y), 
                   self.annotation_font, 1.0, color, 3)
        
        return frame
    
    def draw_behavior_summary_panel(self, frame, behavior_summary, frame_number):
        """Draw overall behavior summary panel"""
        panel_x = frame.shape[1] - self.panel_width - 20
        panel_y = 20
        
        # Create summary panel background
        panel_bg = np.zeros((250, self.panel_width, 3), dtype=np.uint8)
        panel_bg[:] = [20, 20, 20]  # Dark background
        
        # Add border
        cv2.rectangle(panel_bg, (0, 0), (self.panel_width-1, 249), 
                     self.colors['border'], 2)
        
        # Overlay panel
        frame = self.overlay_panel(frame, panel_bg, panel_x, panel_y)
        
        # Title
        title = "Behavior Summary"
        cv2.putText(frame, title, (panel_x + 10, panel_y + 25), 
                   self.annotation_font, 0.7, self.colors['text'], 2)
        
        # Total students
        total_text = f"Total Students: {behavior_summary['total_students']}"
        cv2.putText(frame, total_text, (panel_x + 10, panel_y + 50), 
                   self.annotation_font, 0.5, self.colors['text'], 1)
        
        # Behavior breakdown
        y_offset = 80
        for behavior, count in behavior_summary['behavior_counts'].items():
            percentage = behavior_summary['behavior_percentages'][behavior]
            color = self.get_behavior_color(behavior)
            
            # Behavior name and count
            behavior_text = f"{behavior}: {count} ({percentage:.1f}%)"
            cv2.putText(frame, behavior_text, (panel_x + 10, panel_y + y_offset), 
                       self.annotation_font, 0.4, color, 1)
            
            # Progress bar
            bar_width = int(150 * (percentage / 100))
            cv2.rectangle(frame, (panel_x + 10, panel_y + y_offset + 5), 
                         (panel_x + 10 + bar_width, panel_y + y_offset + 15), 
                         color, -1)
            
            y_offset += 25
        
        # Most common behavior
        most_common = behavior_summary['most_common_behavior']
        common_text = f"Most Common: {most_common}"
        cv2.putText(frame, common_text, (panel_x + 10, panel_y + 220), 
                   self.annotation_font, 0.5, self.colors['highlight'], 2)
        
        return frame
    
    def draw_classroom_classification(self, frame, classification_type, confidence, classification_info):
        """Draw classroom classification display"""
        if not classification_info:
            return frame
        
        # Create classification panel
        panel_width = 400
        panel_height = 120
        panel_x = frame.shape[1] - panel_width - 20
        panel_y = 20
        
        # Create panel background
        panel_bg = np.zeros((panel_height, panel_width, 3), dtype=np.uint8)
        color = classification_info['color']
        panel_bg[:] = [int(c * 0.2) for c in color]  # Dark background
        
        # Add border
        cv2.rectangle(panel_bg, (0, 0), (panel_width-1, panel_height-1), color, 3)
        
        # Overlay panel
        frame = self.overlay_panel(frame, panel_bg, panel_x, panel_y)
        
        # Title
        title = f"CLASSROOM TYPE: {classification_type.upper()}"
        cv2.putText(frame, title, (panel_x + 10, panel_y + 25), 
                   self.annotation_font, 0.7, color, 2)
        
        # Icon
        icon = classification_info['icon']
        cv2.putText(frame, icon, (panel_x + 10, panel_y + 50), 
                   self.annotation_font, 1.0, color, 2)
        
        # Description
        description = classification_info['description']
        cv2.putText(frame, description, (panel_x + 50, panel_y + 50), 
                   self.annotation_font, 0.5, self.colors['text'], 1)
        
        # Confidence
        confidence_text = f"Confidence: {confidence:.1%}"
        cv2.putText(frame, confidence_text, (panel_x + 10, panel_y + 75), 
                   self.annotation_font, 0.5, color, 2)
        
        # Characteristics
        characteristics = classification_info['characteristics']
        char_text = " | ".join(characteristics[:2])  # Show first 2 characteristics
        cv2.putText(frame, char_text, (panel_x + 10, panel_y + 95), 
                   self.annotation_font, 0.4, self.colors['text'], 1)
        
        return frame
    
    def draw_video_type_display(self, frame, classification_type, classification_info, frame_number):
        """Draw video type display with detailed information"""
        if not classification_info:
            return frame
        
        # Create video type panel
        panel_width = 350
        panel_height = 140
        panel_x = 20
        panel_y = frame.shape[0] - panel_height - 20
        
        # Create panel background
        panel_bg = np.zeros((panel_height, panel_width, 3), dtype=np.uint8)
        color = classification_info['color']
        panel_bg[:] = [int(c * 0.15) for c in color]  # Dark background
        
        # Add border
        cv2.rectangle(panel_bg, (0, 0), (panel_width-1, panel_height-1), color, 2)
        
        # Overlay panel
        frame = self.overlay_panel(frame, panel_bg, panel_x, panel_y)
        
        # Title
        title = f"VIDEO TYPE: {classification_type.upper()}"
        cv2.putText(frame, title, (panel_x + 10, panel_y + 25), 
                   self.annotation_font, 0.6, color, 2)
        
        # Icon and description
        icon = classification_info['icon']
        cv2.putText(frame, icon, (panel_x + 10, panel_y + 50), 
                   self.annotation_font, 1.2, color, 2)
        
        description = classification_info['description']
        cv2.putText(frame, description, (panel_x + 50, panel_y + 50), 
                   self.annotation_font, 0.4, self.colors['text'], 1)
        
        # Characteristics
        characteristics = classification_info['characteristics']
        char_text = " | ".join(characteristics[:2])
        cv2.putText(frame, char_text, (panel_x + 10, panel_y + 75), 
                   self.annotation_font, 0.35, self.colors['text'], 1)
        
        # Frame info
        frame_info = f"Frame: {frame_number}"
        cv2.putText(frame, frame_info, (panel_x + 10, panel_y + 95), 
                   self.annotation_font, 0.4, color, 1)
        
        # Add fast tracking indicator if available
        self.draw_fast_tracking_indicator(frame, panel_x, panel_y + 115)
        
        # Add video type indicator
        self.draw_video_type_indicator(frame, classification_type, color)
        
        return frame
    
    def draw_video_type_indicator(self, frame, classification_type, color):
        """Draw video type indicator in corner"""
        # Create indicator circle
        indicator_size = 30
        indicator_x = frame.shape[1] - indicator_size - 20
        indicator_y = frame.shape[0] - indicator_size - 20
        
        # Draw circle
        cv2.circle(frame, (indicator_x + indicator_size//2, indicator_y + indicator_size//2), 
                  indicator_size//2, color, -1)
        
        # Draw border
        cv2.circle(frame, (indicator_x + indicator_size//2, indicator_y + indicator_size//2), 
                  indicator_size//2, (255, 255, 255), 2)
        
        # Add type abbreviation
        type_abbrev = {
            'lecture': 'LEC',
            'chaos': 'CHA',
            'activity': 'ACT',
            'unknown': 'UNK'
        }
        
        abbrev = type_abbrev.get(classification_type, 'UNK')
        cv2.putText(frame, abbrev, (indicator_x + 5, indicator_y + 20), 
                   self.annotation_font, 0.5, (255, 255, 255), 2)
    
    def draw_fast_tracking_indicator(self, frame, panel_x, panel_y):
        """Draw fast tracking data indicator"""
        import os
        import pickle
        
        # Check if fast tracking data is available
        if os.path.exists('improved_student_data.pkl'):
            try:
                with open('improved_student_data.pkl', 'rb') as f:
                    data = pickle.load(f)
                
                students_count = len(data.get('students', {}))
                
                # Draw fast tracking indicator
                fast_text = f"⚡ Fast: {students_count} students"
                cv2.putText(frame, fast_text, (panel_x + 10, panel_y), 
                           self.annotation_font, 0.35, (255, 255, 0), 1)  # Yellow color
                
            except Exception:
                pass  # Silently ignore if can't load data
    
    def draw_classification_heatmap(self, frame, student_positions, classification_type):
        """Draw classification-specific heatmap"""
        if not student_positions:
            return frame
        
        # Create heatmap overlay
        heatmap = np.zeros(frame.shape[:2], dtype=np.float32)
        
        # Define heatmap patterns based on classification
        if classification_type == 'lecture':
            # Focus on front-center area
            center_x, center_y = frame.shape[1] // 2, frame.shape[0] // 2
            for student_id, position in student_positions.items():
                x, y = int(position[0]), int(position[1])
                if 0 <= x < frame.shape[1] and 0 <= y < frame.shape[0]:
                    # Higher intensity for front-center positions
                    distance_from_center = np.sqrt((x - center_x)**2 + (y - center_y)**2)
                    intensity = max(0.1, 1.0 - (distance_from_center / 500))
                    cv2.circle(heatmap, (x, y), 40, intensity, -1)
        
        elif classification_type == 'chaos':
            # Random scattered pattern
            for student_id, position in student_positions.items():
                x, y = int(position[0]), int(position[1])
                if 0 <= x < frame.shape[1] and 0 <= y < frame.shape[0]:
                    intensity = 0.3 + np.random.random() * 0.4  # Random intensity
                    cv2.circle(heatmap, (x, y), 30, intensity, -1)
        
        elif classification_type == 'activity':
            # Front clustering pattern
            front_threshold = frame.shape[1] / 3
            for student_id, position in student_positions.items():
                x, y = int(position[0]), int(position[1])
                if 0 <= x < frame.shape[1] and 0 <= y < frame.shape[0]:
                    if x < front_threshold:
                        intensity = 0.8  # High intensity for front
                    else:
                        intensity = 0.2  # Low intensity for back
                    cv2.circle(heatmap, (x, y), 35, intensity, -1)
        
        # Apply Gaussian blur for smooth heatmap
        heatmap = cv2.GaussianBlur(heatmap, (21, 21), 0)
        
        # Normalize heatmap
        heatmap = cv2.normalize(heatmap, None, 0, 255, cv2.NORM_MINMAX)
        heatmap = heatmap.astype(np.uint8)
        
        # Apply colormap
        heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        
        # Blend with original frame
        frame = cv2.addWeighted(frame, 0.7, heatmap_colored, 0.3, 0)
        
        return frame
    
    def get_behavior_color(self, behavior):
        """Get color for behavior type"""
        behavior_colors = {
            'attentive': (0, 255, 0),
            'distracted': (0, 255, 255),
            'fidgety': (255, 165, 0),
            'restless': (0, 0, 255),
            'sleeping': (75, 0, 130),
            'talking': (255, 0, 255),
            'writing': (0, 128, 255),
            'phone_use': (255, 20, 147),
            'engaged': (255, 215, 0),
            'confused': (255, 69, 0),
            'bored': (105, 105, 105),
            'absent': (128, 128, 128),
            'reading': (0, 100, 200),
            'listening': (0, 200, 100),
            'thinking': (150, 75, 0),
            'nodding': (0, 150, 150),
            'shaking_head': (200, 100, 0),
            'laughing': (255, 100, 100),
            'yawning': (100, 100, 200),
            'stretching': (200, 200, 0),
            'whispering': (150, 0, 150),
            'doodling': (0, 150, 0),
            'looking_around': (200, 150, 0),
            'checking_time': (100, 200, 100),
            'eating': (200, 100, 200),
            'packing': (150, 150, 150),
            'raising_hand': (255, 200, 0),
            'leaning_forward': (0, 255, 150),
            'leaning_back': (150, 255, 0),
            'turning_around': (255, 150, 0),
            'taking_notes': (0, 200, 255),
            'standing': (255, 100, 0),
            'sitting': (100, 200, 100),
            'walking': (200, 0, 200),
            'running': (255, 0, 0),
            'jumping': (255, 255, 0),
            'crouching': (150, 100, 50),
            'leaning': (100, 150, 200),
            'pointing': (255, 150, 0),
            'clapping': (255, 200, 100),
            'waving': (200, 255, 100),
            'thumbs_up': (100, 255, 100),
            'thumbs_down': (255, 100, 100),
            'shrugging': (150, 150, 150),
            'face_palm': (200, 100, 150),
            'celebrating': (255, 255, 100),
            'meditating': (100, 100, 255),
            'dancing': (255, 100, 255),
            'exercising': (100, 255, 200),
            'praying': (200, 200, 255)
        }
        return behavior_colors.get(behavior, (255, 255, 255))
    
    def draw_behavior_heatmap(self, frame, student_positions, behavior_data):
        """Draw behavior heatmap overlay"""
        if not student_positions or not behavior_data:
            return frame
        
        # Create heatmap overlay
        heatmap = np.zeros(frame.shape[:2], dtype=np.float32)
        
        for student_id, position in student_positions.items():
            if student_id in behavior_data:
                behavior = behavior_data[student_id].get('current_behavior', 'unknown')
                attention_score = behavior_data[student_id].get('average_attention_score', 0.0)
                
                # Map behavior to heatmap intensity
                intensity_map = {
                    'attentive': 1.0,
                    'listening': 1.0,
                    'engaged': 0.9,
                    'raising_hand': 0.9,
                    'leaning_forward': 0.8,
                    'taking_notes': 0.8,
                    'talking': 0.8,
                    'reading': 0.7,
                    'writing': 0.7,
                    'nodding': 0.6,
                    'thinking': 0.5,
                    'fidgety': 0.5,
                    'confused': 0.4,
                    'shaking_head': 0.4,
                    'distracted': 0.3,
                    'looking_around': 0.3,
                    'whispering': 0.3,
                    'laughing': 0.3,
                    'bored': 0.2,
                    'leaning_back': 0.2,
                    'doodling': 0.2,
                    'stretching': 0.2,
                    'restless': 0.2,
                    'turning_around': 0.2,
                    'phone_use': 0.1,
                    'sleeping': 0.1,
                    'yawning': 0.1,
                    'checking_time': 0.1,
                    'eating': 0.1,
                    'packing': 0.1,
                    'standing': 0.3,
                    'sitting': 0.4,
                    'walking': 0.2,
                    'running': 0.1,
                    'jumping': 0.1,
                    'crouching': 0.2,
                    'leaning': 0.3,
                    'pointing': 0.6,
                    'clapping': 0.4,
                    'waving': 0.5,
                    'thumbs_up': 0.7,
                    'thumbs_down': 0.6,
                    'shrugging': 0.3,
                    'face_palm': 0.2,
                    'celebrating': 0.5,
                    'meditating': 0.8,
                    'dancing': 0.3,
                    'exercising': 0.4,
                    'praying': 0.7,
                    'absent': 0.0
                }
                
                intensity = intensity_map.get(behavior, 0.0) * attention_score
                
                # Add to heatmap
                x, y = int(position[0]), int(position[1])
                if 0 <= x < frame.shape[1] and 0 <= y < frame.shape[0]:
                    # Create circular heatmap point
                    cv2.circle(heatmap, (x, y), 30, intensity, -1)
        
        # Apply Gaussian blur for smooth heatmap
        heatmap = cv2.GaussianBlur(heatmap, (21, 21), 0)
        
        # Normalize heatmap
        heatmap = cv2.normalize(heatmap, None, 0, 255, cv2.NORM_MINMAX)
        heatmap = heatmap.astype(np.uint8)
        
        # Apply colormap
        heatmap_colored = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
        
        # Blend with original frame
        frame = cv2.addWeighted(frame, 0.7, heatmap_colored, 0.3, 0)
        
        return frame
    
    def draw_attention_timeline(self, frame, behavior_data, frame_number):
        """Draw attention timeline for recent frames"""
        if not behavior_data:
            return frame
        
        timeline_x = 20
        timeline_y = frame.shape[0] - 100
        timeline_width = 400
        timeline_height = 60
        
        # Create timeline background
        cv2.rectangle(frame, (timeline_x, timeline_y), 
                     (timeline_x + timeline_width, timeline_y + timeline_height), 
                     (0, 0, 0), -1)
        cv2.rectangle(frame, (timeline_x, timeline_y), 
                     (timeline_x + timeline_width, timeline_y + timeline_height), 
                     (255, 255, 255), 2)
        
        # Title
        cv2.putText(frame, "Attention Timeline", (timeline_x + 10, timeline_y - 10), 
                   self.annotation_font, 0.5, self.colors['text'], 1)
        
        # Draw attention scores for each student
        y_offset = 0
        for student_id, data in behavior_data.items():
            if 'attention_history' in data and data['attention_history']:
                recent_scores = list(data['attention_history'])[-20:]  # Last 20 scores
                if recent_scores:
                    # Draw attention line
                    for i, score in enumerate(recent_scores):
                        x = timeline_x + 10 + (i * (timeline_width - 20) // len(recent_scores))
                        y = timeline_y + timeline_height - 10 - int(score * (timeline_height - 20))
                        
                        color = (0, 255, 0) if score > 0.7 else (0, 255, 255) if score > 0.4 else (0, 0, 255)
                        cv2.circle(frame, (x, y), 2, color, -1)
            
            y_offset += 1
            if y_offset >= 3:  # Limit to 3 students for readability
                break
        
        return frame
