import cv2
import numpy as np
import math
from datetime import datetime, timedelta
from collections import deque
import json

class BehavioralAnalyzer:
    """Analyzes individual student behavioral patterns"""
    
    def __init__(self):
        # Behavioral tracking parameters
        self.movement_history_length = 50  # Keep last 50 positions
        self.attention_history_length = 30  # Keep last 30 attention scores
        self.behavior_update_interval = 10  # Update behavior every 10 frames
        
        # Movement analysis parameters
        self.movement_threshold = 30  # Minimum movement to be considered active
        self.fidget_threshold = 15   # Small movements indicating fidgeting
        self.large_movement_threshold = 80  # Large movements indicating restlessness
        
        # Attention analysis parameters
        self.face_size_threshold = 0.8  # Face size relative to average
        self.face_angle_threshold = 30  # Face angle deviation in degrees
        self.attention_score_weights = {
            'face_size': 0.3,
            'face_angle': 0.3,
            'movement_stability': 0.2,
            'presence_consistency': 0.2
        }
        
        # Behavioral pattern definitions
        self.behavior_patterns = {
            'attentive': {
                'description': 'Focused and engaged',
                'color': (0, 255, 0),  # Green
                'icon': '👁️',
                'criteria': {
                    'min_attention_score': 0.6,  # Lowered threshold for better detection
                    'max_movement_variance': 0.25,  # More tolerant of natural movement
                    'min_presence_ratio': 0.7,  # Lowered threshold
                    'max_face_angle': 20  # Head relatively straight
                }
            },
            'distracted': {
                'description': 'Looking away or not focused',
                'color': (0, 255, 255),  # Yellow
                'icon': '👀',
                'criteria': {
                    'max_attention_score': 0.5,
                    'min_movement_variance': 0.4
                }
            },
            'fidgety': {
                'description': 'Frequent small movements',
                'color': (255, 165, 0),  # Orange
                'icon': '🤏',
                'criteria': {
                    'min_fidget_ratio': 0.3,
                    'max_large_movement_ratio': 0.2
                }
            },
            'restless': {
                'description': 'Large movements, changing position',
                'color': (0, 0, 255),  # Red
                'icon': '🏃',
                'criteria': {
                    'min_large_movement_ratio': 0.3,
                    'min_movement_variance': 0.5
                }
            },
            'sleeping': {
                'description': 'Head down, minimal movement',
                'color': (75, 0, 130),  # Indigo
                'icon': '😴',
                'criteria': {
                    'max_attention_score': 0.3,
                    'max_movement_variance': 0.1,
                    'min_presence_ratio': 0.5,
                    'max_face_angle': 45  # Head tilted down
                }
            },
            'talking': {
                'description': 'Active conversation or participation',
                'color': (255, 0, 255),  # Magenta
                'icon': '💬',
                'criteria': {
                    'min_attention_score': 0.6,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.7
                }
            },
            'writing': {
                'description': 'Writing or taking notes',
                'color': (0, 128, 255),  # Blue
                'icon': '✍️',
                'criteria': {
                    'min_attention_score': 0.5,
                    'max_movement_variance': 0.4,
                    'min_presence_ratio': 0.6,
                    'min_face_angle': -30  # Head slightly down
                }
            },
            'phone_use': {
                'description': 'Using phone or device',
                'color': (255, 20, 147),  # Deep Pink
                'icon': '📱',
                'criteria': {
                    'max_attention_score': 0.4,
                    'min_movement_variance': 0.3,
                    'min_presence_ratio': 0.5,
                    'max_face_angle': 30  # Head tilted down
                }
            },
            'absent': {
                'description': 'Not present or very infrequent',
                'color': (128, 128, 128),  # Gray
                'icon': '👻',
                'criteria': {
                    'max_presence_ratio': 0.3
                }
            },
            'engaged': {
                'description': 'Active participation',
                'color': (255, 215, 0),  # Gold
                'icon': '🎯',
                'criteria': {
                    'min_attention_score': 0.6,
                    'min_presence_ratio': 0.7,
                    'max_movement_variance': 0.4
                }
            },
            'confused': {
                'description': 'Looking around, uncertain',
                'color': (255, 69, 0),  # Red-Orange
                'icon': '🤔',
                'criteria': {
                    'min_attention_score': 0.3,
                    'min_movement_variance': 0.4,
                    'min_presence_ratio': 0.6
                }
            },
            'bored': {
                'description': 'Lack of engagement, minimal activity',
                'color': (105, 105, 105),  # Dim Gray
                'icon': '😑',
                'criteria': {
                    'max_attention_score': 0.4,
                    'max_movement_variance': 0.2,
                    'min_presence_ratio': 0.5
                }
            },
            'reading': {
                'description': 'Reading materials or documents',
                'color': (0, 100, 200),  # Dark Blue
                'icon': '📖',
                'criteria': {
                    'min_attention_score': 0.6,
                    'max_movement_variance': 0.3,
                    'min_presence_ratio': 0.7,
                    'min_face_angle': -20  # Head slightly down
                }
            },
            'listening': {
                'description': 'Actively listening to lecture',
                'color': (0, 200, 100),  # Green
                'icon': '👂',
                'criteria': {
                    'min_attention_score': 0.7,
                    'max_movement_variance': 0.2,
                    'min_presence_ratio': 0.8
                }
            },
            'thinking': {
                'description': 'Deep in thought or contemplation',
                'color': (150, 75, 0),  # Brown
                'icon': '🤔',
                'criteria': {
                    'min_attention_score': 0.5,
                    'max_movement_variance': 0.1,
                    'min_presence_ratio': 0.6
                }
            },
            'nodding': {
                'description': 'Agreeing or understanding',
                'color': (0, 150, 150),  # Teal
                'icon': '👍',
                'criteria': {
                    'min_attention_score': 0.6,
                    'min_movement_variance': 0.3,
                    'min_presence_ratio': 0.7
                }
            },
            'shaking_head': {
                'description': 'Disagreeing or confused',
                'color': (200, 100, 0),  # Orange
                'icon': '👎',
                'criteria': {
                    'min_attention_score': 0.4,
                    'min_movement_variance': 0.3,
                    'min_presence_ratio': 0.6
                }
            },
            'laughing': {
                'description': 'Laughing or finding something funny',
                'color': (255, 100, 100),  # Light Red
                'icon': '😂',
                'criteria': {
                    'min_attention_score': 0.5,
                    'min_movement_variance': 0.4,
                    'min_presence_ratio': 0.6
                }
            },
            'yawning': {
                'description': 'Tired or sleepy',
                'color': (100, 100, 200),  # Light Blue
                'icon': '🥱',
                'criteria': {
                    'max_attention_score': 0.3,
                    'max_movement_variance': 0.2,
                    'min_presence_ratio': 0.4
                }
            },
            'stretching': {
                'description': 'Stretching or adjusting position',
                'color': (200, 200, 0),  # Yellow
                'icon': '🤸',
                'criteria': {
                    'min_movement_variance': 0.5,
                    'min_presence_ratio': 0.5
                }
            },
            'whispering': {
                'description': 'Talking quietly to neighbor',
                'color': (150, 0, 150),  # Purple
                'icon': '🤫',
                'criteria': {
                    'min_attention_score': 0.3,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.6
                }
            },
            'doodling': {
                'description': 'Drawing or doodling',
                'color': (0, 150, 0),  # Green
                'icon': '✏️',
                'criteria': {
                    'max_attention_score': 0.4,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.5,
                    'min_face_angle': -25  # Head down
                }
            },
            'looking_around': {
                'description': 'Looking around the room',
                'color': (200, 150, 0),  # Gold
                'icon': '👀',
                'criteria': {
                    'max_attention_score': 0.4,
                    'min_movement_variance': 0.3,
                    'min_presence_ratio': 0.6
                }
            },
            'checking_time': {
                'description': 'Checking watch or clock',
                'color': (100, 200, 100),  # Light Green
                'icon': '⌚',
                'criteria': {
                    'max_attention_score': 0.3,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.4
                }
            },
            'eating': {
                'description': 'Eating or drinking',
                'color': (200, 100, 200),  # Pink
                'icon': '🍎',
                'criteria': {
                    'max_attention_score': 0.3,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.4
                }
            },
            'packing': {
                'description': 'Packing up or preparing to leave',
                'color': (150, 150, 150),  # Gray
                'icon': '🎒',
                'criteria': {
                    'max_attention_score': 0.2,
                    'min_movement_variance': 0.4,
                    'min_presence_ratio': 0.3
                }
            },
            'raising_hand': {
                'description': 'Raising hand to ask question',
                'color': (255, 200, 0),  # Bright Yellow
                'icon': '✋',
                'criteria': {
                    'min_attention_score': 0.7,
                    'min_movement_variance': 0.3,
                    'min_presence_ratio': 0.8
                }
            },
            'leaning_forward': {
                'description': 'Leaning forward, interested',
                'color': (0, 255, 150),  # Bright Green
                'icon': '📐',
                'criteria': {
                    'min_attention_score': 0.6,
                    'max_movement_variance': 0.2,
                    'min_presence_ratio': 0.7
                }
            },
            'leaning_back': {
                'description': 'Leaning back, relaxed',
                'color': (150, 255, 0),  # Lime
                'icon': '🪑',
                'criteria': {
                    'max_attention_score': 0.5,
                    'max_movement_variance': 0.2,
                    'min_presence_ratio': 0.6
                }
            },
            'turning_around': {
                'description': 'Turning to look behind',
                'color': (255, 150, 0),  # Orange
                'icon': '🔄',
                'criteria': {
                    'max_attention_score': 0.3,
                    'min_movement_variance': 0.4,
                    'min_presence_ratio': 0.5
                }
            },
            'taking_notes': {
                'description': 'Actively taking notes',
                'color': (0, 200, 255),  # Cyan
                'icon': '📝',
                'criteria': {
                    'min_attention_score': 0.6,
                    'max_movement_variance': 0.3,
                    'min_presence_ratio': 0.7,
                    'min_face_angle': -30  # Head down
                }
            },
            'standing': {
                'description': 'Standing up or out of seat',
                'color': (255, 100, 0),  # Orange
                'icon': '🧍',
                'criteria': {
                    'min_movement_variance': 0.4,
                    'min_presence_ratio': 0.6,
                    'max_face_angle': 60  # Head up
                }
            },
            'sitting': {
                'description': 'Sitting in seat',
                'color': (100, 200, 100),  # Light Green
                'icon': '🪑',
                'criteria': {
                    'max_movement_variance': 0.3,
                    'min_presence_ratio': 0.7,
                    'max_face_angle': 30  # Head level
                }
            },
            'walking': {
                'description': 'Walking or moving around',
                'color': (200, 0, 200),  # Magenta
                'icon': '🚶',
                'criteria': {
                    'min_movement_variance': 0.6,
                    'min_presence_ratio': 0.5
                }
            },
            'running': {
                'description': 'Running or fast movement',
                'color': (255, 0, 0),  # Red
                'icon': '🏃',
                'criteria': {
                    'min_movement_variance': 0.8,
                    'min_presence_ratio': 0.4
                }
            },
            'jumping': {
                'description': 'Jumping or bouncing',
                'color': (255, 255, 0),  # Yellow
                'icon': '🦘',
                'criteria': {
                    'min_movement_variance': 0.9,
                    'min_presence_ratio': 0.3
                }
            },
            'crouching': {
                'description': 'Crouching or bending down',
                'color': (150, 100, 50),  # Brown
                'icon': '🦆',
                'criteria': {
                    'max_face_angle': -45,  # Head down
                    'min_presence_ratio': 0.5
                }
            },
            'leaning': {
                'description': 'Leaning on desk or wall',
                'color': (100, 150, 200),  # Light Blue
                'icon': '🤸',
                'criteria': {
                    'max_movement_variance': 0.2,
                    'min_presence_ratio': 0.6,
                    'max_face_angle': 45  # Head tilted
                }
            },
            'pointing': {
                'description': 'Pointing at something',
                'color': (255, 150, 0),  # Orange
                'icon': '👉',
                'criteria': {
                    'min_attention_score': 0.6,
                    'min_movement_variance': 0.3,
                    'min_presence_ratio': 0.7
                }
            },
            'clapping': {
                'description': 'Clapping hands',
                'color': (255, 200, 100),  # Light Orange
                'icon': '👏',
                'criteria': {
                    'min_movement_variance': 0.5,
                    'min_presence_ratio': 0.6
                }
            },
            'waving': {
                'description': 'Waving hand',
                'color': (200, 255, 100),  # Light Green
                'icon': '👋',
                'criteria': {
                    'min_movement_variance': 0.4,
                    'min_presence_ratio': 0.6
                }
            },
            'thumbs_up': {
                'description': 'Giving thumbs up',
                'color': (100, 255, 100),  # Green
                'icon': '👍',
                'criteria': {
                    'min_attention_score': 0.7,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.8
                }
            },
            'thumbs_down': {
                'description': 'Giving thumbs down',
                'color': (255, 100, 100),  # Light Red
                'icon': '👎',
                'criteria': {
                    'min_attention_score': 0.6,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.7
                }
            },
            'shrugging': {
                'description': 'Shrugging shoulders',
                'color': (150, 150, 150),  # Gray
                'icon': '🤷',
                'criteria': {
                    'min_movement_variance': 0.3,
                    'min_presence_ratio': 0.5
                }
            },
            'face_palm': {
                'description': 'Face palm or frustration',
                'color': (200, 100, 150),  # Pink
                'icon': '🤦',
                'criteria': {
                    'max_attention_score': 0.3,
                    'min_movement_variance': 0.2,
                    'min_presence_ratio': 0.4
                }
            },
            'celebrating': {
                'description': 'Celebrating or cheering',
                'color': (255, 255, 100),  # Bright Yellow
                'icon': '🎉',
                'criteria': {
                    'min_movement_variance': 0.6,
                    'min_presence_ratio': 0.5
                }
            },
            'meditating': {
                'description': 'Meditating or deep breathing',
                'color': (100, 100, 255),  # Light Blue
                'icon': '🧘',
                'criteria': {
                    'max_movement_variance': 0.1,
                    'min_presence_ratio': 0.8,
                    'max_face_angle': 15  # Head level
                }
            },
            'dancing': {
                'description': 'Dancing or rhythmic movement',
                'color': (255, 100, 255),  # Magenta
                'icon': '💃',
                'criteria': {
                    'min_movement_variance': 0.7,
                    'min_presence_ratio': 0.4
                }
            },
            'exercising': {
                'description': 'Exercising or physical activity',
                'color': (100, 255, 200),  # Light Green
                'icon': '🏋️',
                'criteria': {
                    'min_movement_variance': 0.6,
                    'min_presence_ratio': 0.5
                }
            },
            'praying': {
                'description': 'Praying or hands together',
                'color': (200, 200, 255),  # Light Purple
                'icon': '🙏',
                'criteria': {
                    'max_movement_variance': 0.2,
                    'min_presence_ratio': 0.7,
                    'max_face_angle': 30  # Head slightly down
                }
            }
        }
    
    def classify_classroom_type(self, behavior_data, student_positions):
        """Classify classroom into Lecture, Chaos, or Activity based on student behaviors and positions"""
        if not behavior_data or not student_positions:
            return 'unknown', 0.0
        
        # Count behaviors
        behavior_counts = {}
        total_students = len(behavior_data)
        
        for student_id, data in behavior_data.items():
            behavior = data.get('current_behavior', 'unknown')
            behavior_counts[behavior] = behavior_counts.get(behavior, 0) + 1
        
        # Calculate behavior percentages
        behavior_percentages = {}
        for behavior, count in behavior_counts.items():
            behavior_percentages[behavior] = (count / total_students) * 100 if total_students > 0 else 0
        
        # Enhanced classification criteria with multiple factors
        classification_scores = {}
        
        # LECTURE: High attention, low movement, organized seating
        attentive_behaviors = ['attentive', 'listening', 'reading', 'taking_notes']
        attentive_count = sum(behavior_counts.get(behavior, 0) for behavior in attentive_behaviors)
        attentive_percentage = (attentive_count / total_students) * 100 if total_students > 0 else 0
        
        # Calculate movement stability
        movement_stability = self.calculate_movement_stability(behavior_data)
        
        # Calculate seating organization
        seating_organization = self.calculate_seating_organization(student_positions)
        
        # Lecture score combines attention, stability, and organization
        lecture_score = (
            attentive_percentage * 0.5 +  # 50% weight on attention
            movement_stability * 0.3 +     # 30% weight on movement stability
            seating_organization * 0.2     # 20% weight on seating organization
        )
        classification_scores['lecture'] = min(100, lecture_score)
        
        # CHAOS: High movement, random behaviors, scattered positions
        chaos_behaviors = ['fidgety', 'restless', 'talking', 'whispering', 'looking_around', 
                          'turning_around', 'walking', 'running', 'jumping', 'dancing', 'sleeping']
        chaos_count = sum(behavior_counts.get(behavior, 0) for behavior in chaos_behaviors)
        chaos_percentage = (chaos_count / total_students) * 100 if total_students > 0 else 0
        
        # Calculate movement intensity
        movement_intensity = self.calculate_movement_intensity(behavior_data)
        
        # Calculate position scattering
        position_scattering = self.calculate_position_scattering(student_positions)
        
        # Chaos score combines chaos behaviors, movement intensity, and scattering
        chaos_score = (
            chaos_percentage * 0.4 +      # 40% weight on chaos behaviors
            movement_intensity * 0.4 +     # 40% weight on movement intensity
            position_scattering * 0.2     # 20% weight on position scattering
        )
        classification_scores['chaos'] = min(100, chaos_score)
        
        # ACTIVITY: Front clustering, engaging behaviors, interactive patterns
        activity_behaviors = ['raising_hand', 'pointing', 'clapping', 'waving', 'thumbs_up', 
                             'celebrating', 'writing', 'engaged', 'nodding', 'shaking_head']
        activity_count = sum(behavior_counts.get(behavior, 0) for behavior in activity_behaviors)
        activity_percentage = (activity_count / total_students) * 100 if total_students > 0 else 0
        
        # Calculate front clustering with improved algorithm
        front_clustering = self.calculate_front_clustering(student_positions)
        
        # Calculate interaction patterns
        interaction_patterns = self.calculate_interaction_patterns(behavior_data)
        
        # Activity score combines activity behaviors, front clustering, and interactions
        activity_score = (
            activity_percentage * 0.3 +    # 30% weight on activity behaviors
            front_clustering * 0.5 +      # 50% weight on front clustering
            interaction_patterns * 0.2     # 20% weight on interaction patterns
        )
        classification_scores['activity'] = min(100, activity_score)
        
        # Analyze behavior trends for additional context
        trend_analysis = self.analyze_behavior_trends(behavior_data)
        
        # Adjust scores based on trends
        if trend_analysis['increasing_attention'] > trend_analysis['decreasing_attention']:
            classification_scores['lecture'] *= 1.1  # Boost lecture score
        if trend_analysis['increasing_movement'] > trend_analysis['decreasing_movement']:
            classification_scores['chaos'] *= 1.1  # Boost chaos score
        
        # Apply temporal smoothing if we have history
        if hasattr(self, 'classification_history') and len(self.classification_history) > 0:
            classification_scores = self.apply_temporal_smoothing(classification_scores)
        
        # Find best classification
        best_classification = max(classification_scores, key=classification_scores.get)
        best_score = classification_scores[best_classification]
        
        # Dynamic threshold based on data quality
        threshold = self.calculate_dynamic_threshold(behavior_data, student_positions)
        
        # Only classify if confidence is high enough
        if best_score >= threshold:
            return best_classification, best_score / 100.0
        else:
            return 'unknown', 0.0
    
    def get_classification_info(self, classification_type):
        """Get information about classification type"""
        classification_info = {
            'lecture': {
                'description': 'Traditional lecture with attentive students',
                'color': (0, 255, 0),  # Green
                'icon': '📚',
                'characteristics': ['High attention', 'Minimal movement', 'Front-facing']
            },
            'chaos': {
                'description': 'Disorganized with random movements',
                'color': (0, 0, 255),  # Red
                'icon': '🌪️',
                'characteristics': ['High movement', 'Random behaviors', 'Distracted students']
            },
            'activity': {
                'description': 'Interactive activity with front clustering',
                'color': (255, 165, 0),  # Orange
                'icon': '🎯',
                'characteristics': ['Front clustering', 'Engaging behaviors', 'Active participation']
            },
            'unknown': {
                'description': 'Unable to classify classroom type',
                'color': (128, 128, 128),  # Gray
                'icon': '❓',
                'characteristics': ['Insufficient data', 'Mixed behaviors']
            }
        }
        return classification_info.get(classification_type, classification_info['unknown'])
    
    def calculate_movement_stability(self, behavior_data):
        """Calculate how stable the movement patterns are (higher = more stable)"""
        if not behavior_data:
            return 0.0
        
        total_stability = 0.0
        count = 0
        
        for student_id, data in behavior_data.items():
            if 'movement_history' in data and len(data['movement_history']) > 1:
                movement_metrics = self.calculate_movement_metrics(list(data['movement_history']))
                # Lower variance = higher stability
                stability = max(0, 100 - (movement_metrics['movement_variance'] * 100))
                total_stability += stability
                count += 1
        
        return total_stability / count if count > 0 else 0.0
    
    def calculate_seating_organization(self, student_positions):
        """Calculate how organized the seating arrangement is"""
        if len(student_positions) < 3:
            return 0.0
        
        positions = list(student_positions.values())
        
        # Check for grid-like patterns
        x_coords = [pos[0] for pos in positions]
        y_coords = [pos[1] for pos in positions]
        
        # Calculate spacing consistency
        x_coords.sort()
        y_coords.sort()
        
        x_spacing_variance = np.var(np.diff(x_coords)) if len(x_coords) > 1 else 0
        y_spacing_variance = np.var(np.diff(y_coords)) if len(y_coords) > 1 else 0
        
        # Lower variance = more organized
        organization_score = max(0, 100 - (x_spacing_variance + y_spacing_variance) / 1000)
        return min(100, organization_score)
    
    def calculate_movement_intensity(self, behavior_data):
        """Calculate overall movement intensity in the classroom"""
        if not behavior_data:
            return 0.0
        
        total_intensity = 0.0
        count = 0
        
        for student_id, data in behavior_data.items():
            if 'movement_history' in data and len(data['movement_history']) > 1:
                movement_metrics = self.calculate_movement_metrics(list(data['movement_history']))
                intensity = movement_metrics['movement_variance'] * 100
                total_intensity += intensity
                count += 1
        
        return total_intensity / count if count > 0 else 0.0
    
    def calculate_position_scattering(self, student_positions):
        """Calculate how scattered the student positions are"""
        if len(student_positions) < 3:
            return 0.0
        
        positions = list(student_positions.values())
        
        # Calculate centroid
        centroid_x = np.mean([pos[0] for pos in positions])
        centroid_y = np.mean([pos[1] for pos in positions])
        
        # Calculate average distance from centroid
        distances = [np.sqrt((pos[0] - centroid_x)**2 + (pos[1] - centroid_y)**2) for pos in positions]
        avg_distance = np.mean(distances)
        
        # Higher average distance = more scattered
        scattering_score = min(100, avg_distance / 10)  # Normalize
        return scattering_score
    
    def calculate_front_clustering(self, student_positions):
        """Calculate clustering in the front area with improved algorithm"""
        if not student_positions:
            return 0.0
        
        # Define front area (first 40% of screen width)
        screen_width = 1920
        front_threshold = screen_width * 0.4
        
        front_students = []
        back_students = []
        
        for student_id, position in student_positions.items():
            if position[0] < front_threshold:
                front_students.append(position)
            else:
                back_students.append(position)
        
        if len(front_students) < 2:
            return 0.0
        
        # Calculate clustering density in front area
        front_density = len(front_students) / (front_threshold * 1080) * 1000000  # Normalize
        
        # Calculate clustering tightness (how close students are to each other)
        if len(front_students) >= 2:
            distances = []
            for i in range(len(front_students)):
                for j in range(i + 1, len(front_students)):
                    dist = np.sqrt((front_students[i][0] - front_students[j][0])**2 + 
                                 (front_students[i][1] - front_students[j][1])**2)
                    distances.append(dist)
            
            avg_distance = np.mean(distances) if distances else 0
            tightness_score = max(0, 100 - avg_distance / 10)  # Closer = higher score
        else:
            tightness_score = 0
        
        # Combine density and tightness
        clustering_score = (front_density * 0.6 + tightness_score * 0.4)
        return min(100, clustering_score)
    
    def calculate_interaction_patterns(self, behavior_data):
        """Calculate interaction patterns between students"""
        if not behavior_data:
            return 0.0
        
        interaction_behaviors = ['talking', 'whispering', 'nodding', 'shaking_head', 'pointing']
        interaction_count = 0
        
        for student_id, data in behavior_data.items():
            behavior = data.get('current_behavior', 'unknown')
            if behavior in interaction_behaviors:
                interaction_count += 1
        
        interaction_percentage = (interaction_count / len(behavior_data)) * 100
        return min(100, interaction_percentage * 2)  # Boost interaction score
    
    def apply_temporal_smoothing(self, classification_scores):
        """Apply temporal smoothing to reduce classification noise"""
        if not hasattr(self, 'classification_history') or len(self.classification_history) < 3:
            return classification_scores
        
        # Get recent classifications
        recent_classifications = [entry['classification'] for entry in self.classification_history[-5:]]
        
        # Calculate frequency of each classification type
        classification_freq = {}
        for classification in recent_classifications:
            classification_freq[classification] = classification_freq.get(classification, 0) + 1
        
        # Apply smoothing weights
        smoothing_factor = 0.3  # 30% weight to historical data
        smoothed_scores = {}
        
        for classification_type, current_score in classification_scores.items():
            historical_weight = classification_freq.get(classification_type, 0) / len(recent_classifications)
            smoothed_score = current_score * (1 - smoothing_factor) + (historical_weight * 100) * smoothing_factor
            smoothed_scores[classification_type] = smoothed_score
        
        return smoothed_scores
    
    def calculate_dynamic_threshold(self, behavior_data, student_positions):
        """Calculate dynamic threshold based on data quality"""
        base_threshold = 25  # Base threshold
        
        # Adjust based on number of students
        student_count = len(behavior_data)
        if student_count < 10:
            base_threshold += 10  # Higher threshold for small groups
        elif student_count > 30:
            base_threshold -= 5   # Lower threshold for large groups
        
        # Adjust based on data quality
        quality_score = 0
        for student_id, data in behavior_data.items():
            if 'movement_history' in data and len(data['movement_history']) > 5:
                quality_score += 1
        
        quality_percentage = quality_score / len(behavior_data) if behavior_data else 0
        if quality_percentage < 0.5:
            base_threshold += 15  # Higher threshold for poor quality data
        
        return base_threshold
    
    def analyze_behavior_trends(self, behavior_data):
        """Analyze behavior trends over time for better classification"""
        if not behavior_data:
            return {}
        
        trend_analysis = {
            'increasing_attention': 0,
            'decreasing_attention': 0,
            'increasing_movement': 0,
            'decreasing_movement': 0,
            'stable_patterns': 0
        }
        
        for student_id, data in behavior_data.items():
            if 'attention_history' in data and len(data['attention_history']) > 5:
                attention_trend = self.calculate_trend(list(data['attention_history']))
                if attention_trend > 0.1:
                    trend_analysis['increasing_attention'] += 1
                elif attention_trend < -0.1:
                    trend_analysis['decreasing_attention'] += 1
                else:
                    trend_analysis['stable_patterns'] += 1
            
            if 'movement_history' in data and len(data['movement_history']) > 5:
                movement_variance_trend = self.calculate_movement_trend(list(data['movement_history']))
                if movement_variance_trend > 0.1:
                    trend_analysis['increasing_movement'] += 1
                elif movement_variance_trend < -0.1:
                    trend_analysis['decreasing_movement'] += 1
        
        return trend_analysis
    
    def calculate_trend(self, values):
        """Calculate trend direction for a series of values"""
        if len(values) < 2:
            return 0
        
        # Simple linear trend calculation
        x = np.arange(len(values))
        y = np.array(values)
        
        # Calculate slope
        slope = np.polyfit(x, y, 1)[0]
        return slope
    
    def calculate_movement_trend(self, movement_history):
        """Calculate movement variance trend"""
        if len(movement_history) < 5:
            return 0
        
        # Calculate movement variance in windows
        window_size = 3
        variances = []
        
        for i in range(len(movement_history) - window_size + 1):
            window = movement_history[i:i + window_size]
            if len(window) > 1:
                movement_metrics = self.calculate_movement_metrics(window)
                variances.append(movement_metrics['movement_variance'])
        
        if len(variances) < 2:
            return 0
        
        return self.calculate_trend(variances)
    
    def initialize_student_behavior(self, student_id):
        """Initialize behavioral tracking for a new student"""
        return {
            'movement_history': deque(maxlen=self.movement_history_length),
            'attention_history': deque(maxlen=self.attention_history_length),
            'face_size_history': deque(maxlen=self.attention_history_length),
            'face_angle_history': deque(maxlen=self.attention_history_length),
            'presence_history': deque(maxlen=self.attention_history_length),
            'last_update_frame': 0,
            'current_behavior': 'unknown',
            'behavior_confidence': 0.0,
            'behavior_history': deque(maxlen=20),
            'total_movement': 0.0,
            'average_face_size': 0.0,
            'average_attention_score': 0.0
        }
    
    def calculate_movement_metrics(self, position_history):
        """Calculate movement-based behavioral metrics"""
        if len(position_history) < 2:
            return {
                'total_movement': 0.0,
                'movement_variance': 0.0,
                'fidget_ratio': 0.0,
                'large_movement_ratio': 0.0,
                'movement_trend': 'stable'
            }
        
        movements = []
        fidget_count = 0
        large_movement_count = 0
        
        for i in range(1, len(position_history)):
            prev_pos = position_history[i-1]
            curr_pos = position_history[i]
            
            if prev_pos is None or curr_pos is None:
                continue
                
            distance = math.sqrt(
                (curr_pos[0] - prev_pos[0])**2 + 
                (curr_pos[1] - prev_pos[1])**2
            )
            movements.append(distance)
            
            if distance < self.fidget_threshold:
                fidget_count += 1
            elif distance > self.large_movement_threshold:
                large_movement_count += 1
        
        if not movements:
            return {
                'total_movement': 0.0,
                'movement_variance': 0.0,
                'fidget_ratio': 0.0,
                'large_movement_ratio': 0.0,
                'movement_trend': 'stable'
            }
        
        total_movement = sum(movements)
        movement_variance = np.var(movements) if len(movements) > 1 else 0.0
        fidget_ratio = fidget_count / len(movements)
        large_movement_ratio = large_movement_count / len(movements)
        
        # Determine movement trend
        if len(movements) >= 5:
            recent_avg = np.mean(movements[-5:])
            older_avg = np.mean(movements[:-5]) if len(movements) > 5 else recent_avg
            if recent_avg > older_avg * 1.2:
                movement_trend = 'increasing'
            elif recent_avg < older_avg * 0.8:
                movement_trend = 'decreasing'
            else:
                movement_trend = 'stable'
        else:
            movement_trend = 'stable'
        
        return {
            'total_movement': total_movement,
            'movement_variance': movement_variance,
            'fidget_ratio': fidget_ratio,
            'large_movement_ratio': large_movement_ratio,
            'movement_trend': movement_trend
        }
    
    def calculate_attention_score(self, face_size, face_angle, movement_stability, presence_consistency):
        """Calculate overall attention score based on multiple factors"""
        # Normalize face size (assuming typical face size range)
        normalized_face_size = min(1.0, max(0.0, (face_size - 20) / 100))
        
        # Normalize face angle (0-90 degrees to 0-1, where 0 is best)
        normalized_face_angle = max(0.0, 1.0 - (abs(face_angle) / 90.0))
        
        # Movement stability (inverse of variance)
        normalized_movement_stability = max(0.0, 1.0 - min(1.0, movement_stability / 1000))
        
        # Presence consistency
        normalized_presence = presence_consistency
        
        # Weighted combination
        attention_score = (
            normalized_face_size * self.attention_score_weights['face_size'] +
            normalized_face_angle * self.attention_score_weights['face_angle'] +
            normalized_movement_stability * self.attention_score_weights['movement_stability'] +
            normalized_presence * self.attention_score_weights['presence_consistency']
        )
        
        return min(1.0, max(0.0, attention_score))
    
    def analyze_behavior_pattern(self, behavior_data):
        """Analyze current behavior pattern based on collected data"""
        if not behavior_data['movement_history'] or not behavior_data['attention_history']:
            return 'unknown', 0.0
        
        # Calculate current metrics
        movement_metrics = self.calculate_movement_metrics(list(behavior_data['movement_history']))
        avg_attention = np.mean(list(behavior_data['attention_history'])) if behavior_data['attention_history'] else 0.0
        presence_ratio = np.mean(list(behavior_data['presence_history'])) if behavior_data['presence_history'] else 0.0
        avg_face_angle = np.mean(list(behavior_data['face_angle_history'])) if behavior_data['face_angle_history'] else 0.0
        
        # Score each behavior pattern
        pattern_scores = {}
        
        for pattern_name, pattern_info in self.behavior_patterns.items():
            score = 0.0
            criteria_met = 0
            total_criteria = len(pattern_info['criteria'])
            
            criteria = pattern_info['criteria']
            
            # Check each criterion
            if 'min_attention_score' in criteria:
                if avg_attention >= criteria['min_attention_score']:
                    score += 1.0
                    criteria_met += 1
            
            if 'max_attention_score' in criteria:
                if avg_attention <= criteria['max_attention_score']:
                    score += 1.0
                    criteria_met += 1
            
            if 'min_movement_variance' in criteria:
                if movement_metrics['movement_variance'] >= criteria['min_movement_variance']:
                    score += 1.0
                    criteria_met += 1
            
            if 'max_movement_variance' in criteria:
                if movement_metrics['movement_variance'] <= criteria['max_movement_variance']:
                    score += 1.0
                    criteria_met += 1
            
            if 'min_presence_ratio' in criteria:
                if presence_ratio >= criteria['min_presence_ratio']:
                    score += 1.0
                    criteria_met += 1
            
            if 'max_presence_ratio' in criteria:
                if presence_ratio <= criteria['max_presence_ratio']:
                    score += 1.0
                    criteria_met += 1
            
            if 'min_fidget_ratio' in criteria:
                if movement_metrics['fidget_ratio'] >= criteria['min_fidget_ratio']:
                    score += 1.0
                    criteria_met += 1
            
            if 'min_large_movement_ratio' in criteria:
                if movement_metrics['large_movement_ratio'] >= criteria['min_large_movement_ratio']:
                    score += 1.0
                    criteria_met += 1
            
            if 'max_large_movement_ratio' in criteria:
                if movement_metrics['large_movement_ratio'] <= criteria['max_large_movement_ratio']:
                    score += 1.0
                    criteria_met += 1
            
            # Check face angle criteria
            if 'min_face_angle' in criteria:
                if avg_face_angle >= criteria['min_face_angle']:
                    score += 1.0
                    criteria_met += 1
            
            if 'max_face_angle' in criteria:
                if avg_face_angle <= criteria['max_face_angle']:
                    score += 1.0
                    criteria_met += 1
            
            # Normalize score by criteria met
            if total_criteria > 0:
                pattern_scores[pattern_name] = score / total_criteria
        
        # Find best matching pattern
        if pattern_scores:
            best_pattern = max(pattern_scores, key=pattern_scores.get)
            best_score = pattern_scores[best_pattern]
            
            # Only return pattern if confidence is high enough
            if best_score >= 0.5:  # Lowered threshold for more behavior detection
                return best_pattern, best_score
        
        return 'unknown', 0.0
    
    def update_student_behavior(self, student_id, behavior_data, current_position, face_size, face_angle, frame_number):
        """Update behavioral data for a student"""
        # Add current data to history
        behavior_data['movement_history'].append(current_position)
        behavior_data['face_size_history'].append(face_size)
        behavior_data['face_angle_history'].append(face_angle)
        behavior_data['presence_history'].append(1.0)  # Present in this frame
        
        # Calculate movement metrics
        movement_metrics = self.calculate_movement_metrics(list(behavior_data['movement_history']))
        
        # Calculate attention score
        attention_score = self.calculate_attention_score(
            face_size,
            face_angle,
            movement_metrics['movement_variance'],
            np.mean(list(behavior_data['presence_history'])) if behavior_data['presence_history'] else 0.0
        )
        
        behavior_data['attention_history'].append(attention_score)
        
        # Update behavior pattern periodically
        if frame_number - behavior_data['last_update_frame'] >= self.behavior_update_interval:
            current_behavior, confidence = self.analyze_behavior_pattern(behavior_data)
            behavior_data['current_behavior'] = current_behavior
            behavior_data['behavior_confidence'] = confidence
            behavior_data['behavior_history'].append(current_behavior)
            behavior_data['last_update_frame'] = frame_number
        
        # Update averages
        behavior_data['total_movement'] = movement_metrics['total_movement']
        behavior_data['average_face_size'] = np.mean(list(behavior_data['face_size_history']))
        behavior_data['average_attention_score'] = np.mean(list(behavior_data['attention_history']))
        
        # Store current position for classification
        behavior_data['current_position'] = current_position
        
        return behavior_data
    
    def get_behavior_annotation(self, student_id, behavior_data, position):
        """Generate visual annotation for student behavior"""
        if not behavior_data or behavior_data['current_behavior'] == 'unknown':
            return None
        
        pattern_info = self.behavior_patterns.get(behavior_data['current_behavior'], {})
        color = pattern_info.get('color', (255, 255, 255))
        icon = pattern_info.get('icon', '❓')
        description = pattern_info.get('description', 'Unknown behavior')
        confidence = behavior_data.get('behavior_confidence', 0.0)
        
        return {
            'student_id': student_id,
            'behavior': behavior_data['current_behavior'],
            'description': description,
            'icon': icon,
            'color': color,
            'confidence': confidence,
            'position': position,
            'attention_score': behavior_data.get('average_attention_score', 0.0),
            'movement_total': behavior_data.get('total_movement', 0.0)
        }
    
    def get_behavior_summary(self, all_behavior_data):
        """Get summary of all student behaviors"""
        behavior_counts = {}
        total_students = len(all_behavior_data)
        
        for student_id, behavior_data in all_behavior_data.items():
            behavior = behavior_data.get('current_behavior', 'unknown')
            behavior_counts[behavior] = behavior_counts.get(behavior, 0) + 1
        
        # Calculate percentages
        behavior_percentages = {}
        for behavior, count in behavior_counts.items():
            behavior_percentages[behavior] = (count / total_students) * 100 if total_students > 0 else 0
        
        return {
            'total_students': total_students,
            'behavior_counts': behavior_counts,
            'behavior_percentages': behavior_percentages,
            'most_common_behavior': max(behavior_counts, key=behavior_counts.get) if behavior_counts else 'unknown'
        }
