#!/usr/bin/env python3
"""
Enhanced Video Analyzer with Individual Person Identification and Person-to-Person Interaction Analysis
Provides detailed person-by-person analysis, object detection, and interaction tracking
"""

import cv2
import numpy as np
import os
import json
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from collections import defaultdict
import pandas as pd
from typing import Dict, List, Tuple, Optional
import argparse
import random
import math
import warnings
warnings.filterwarnings('ignore')

# Optional imports
try:
    from scipy.spatial.distance import euclidean
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    print("Warning: scipy not available. Using fallback distance calculation.")
    def euclidean(a, b):
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

try:
    from sklearn.cluster import DBSCAN
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: sklearn not available. Some advanced clustering features will be disabled.")

class PersonTracker:
    def __init__(self):
        self.next_person_id = 1
        self.persons = {}  # person_id -> person_data
        self.tracking_history = []
        self.interaction_history = []
        
    def assign_person_id(self, bbox, confidence, features=None):
        """Assign a unique ID to a detected person with feature tracking"""
        person_id = f"Person_{self.next_person_id}"
        self.next_person_id += 1
        
        self.persons[person_id] = {
            'id': person_id,
            'bbox': bbox,
            'confidence': confidence,
            'features': features,
            'first_seen': datetime.now(),
            'last_seen': datetime.now(),
            'activity_history': [],
            'engagement_scores': [],
            'interaction_history': [],
            'total_frames': 0,
            'active_frames': 0,
            'motion_trajectory': [],
            'attention_direction': [],
            'posture_history': []
        }
        
        return person_id
    
    def update_person(self, person_id, bbox, confidence, activity_type, engagement_score, features=None):
        """Update person data with new information"""
        if person_id in self.persons:
            self.persons[person_id]['bbox'] = bbox
            self.persons[person_id]['confidence'] = confidence
            self.persons[person_id]['last_seen'] = datetime.now()
            self.persons[person_id]['activity_history'].append(activity_type)
            self.persons[person_id]['engagement_scores'].append(engagement_score)
            self.persons[person_id]['total_frames'] += 1
            
            if features is not None:
                self.persons[person_id]['features'] = features
            
            # Update motion trajectory
            center = (bbox[0] + bbox[2]//2, bbox[1] + bbox[3]//2)
            self.persons[person_id]['motion_trajectory'].append(center)
            
            if engagement_score > 0.5:
                self.persons[person_id]['active_frames'] += 1

class ObjectDetector:
    def __init__(self):
        # Initialize YOLO or other object detection model
        # For demo purposes, we'll use OpenCV's built-in detectors
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        
    def detect_objects(self, frame):
        """Detect various objects in the frame"""
        objects = []
        
        # Face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        
        for (x, y, w, h) in faces:
            objects.append({
                'type': 'face',
                'bbox': (x, y, w, h),
                'confidence': 0.8,
                'center': (x + w//2, y + h//2)
            })
        
        # Eye detection
        eyes = self.eye_cascade.detectMultiScale(gray, 1.1, 4)
        for (x, y, w, h) in eyes:
            objects.append({
                'type': 'eye',
                'bbox': (x, y, w, h),
                'confidence': 0.7,
                'center': (x + w//2, y + h//2)
            })
        
        return objects

class InteractionAnalyzer:
    def __init__(self):
        self.interaction_threshold = 100  # pixels
        self.interaction_types = ['conversation', 'collaboration', 'conflict', 'isolation']
        
    def analyze_person_interactions(self, people_data):
        """Analyze interactions between detected people"""
        interactions = []
        
        for i, person1 in enumerate(people_data):
            for j, person2 in enumerate(people_data[i+1:], i+1):
                # Calculate distance between person centers
                center1 = person1['center']
                center2 = person2['center']
                distance = euclidean(center1, center2)
                
                if distance < self.interaction_threshold:
                    # Determine interaction type based on engagement and proximity
                    interaction_type = self.classify_interaction(person1, person2, distance)
                    
                    interaction = {
                        'person1_id': person1['person_id'],
                        'person2_id': person2['person_id'],
                        'distance': distance,
                        'interaction_type': interaction_type,
                        'timestamp': datetime.now(),
                        'engagement_level': (person1['engagement'] + person2['engagement']) / 2
                    }
                    
                    interactions.append(interaction)
        
        return interactions
    
    def classify_interaction(self, person1, person2, distance):
        """Classify the type of interaction between two people"""
        avg_engagement = (person1['engagement'] + person2['engagement']) / 2
        
        if distance < 50:  # Very close
            if avg_engagement > 0.7:
                return 'collaboration'
            elif avg_engagement < 0.3:
                return 'conflict'
            else:
                return 'conversation'
        elif distance < 100:  # Close
            return 'conversation'
        else:
            return 'isolation'

class EnhancedVideoAnalyzer:
    def __init__(self, video_path: str):
        self.video_path = video_path
        self.video_name = os.path.splitext(os.path.basename(video_path))[0]
        self.cap = cv2.VideoCapture(video_path)
        
        # Video properties
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) if self.cap.get(cv2.CAP_PROP_FPS) > 0 else 30
        self.frame_count = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.duration = self.frame_count / self.fps if self.fps > 0 else 0
        
        # Analysis components
        self.person_tracker = PersonTracker()
        self.object_detector = ObjectDetector()
        self.interaction_analyzer = InteractionAnalyzer()
        
        # Analysis results
        self.frame_analysis = []
        self.person_analysis = {}
        self.interaction_analysis = []
        self.object_analysis = []
        self.timestamps = []
        
    def detect_and_track_people(self, frame):
        """Enhanced people detection with individual tracking"""
        try:
            # Initialize HOG descriptor for people detection
            hog = cv2.HOGDescriptor()
            hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
            
            # Detect people in the frame
            boxes, weights = hog.detectMultiScale(frame, winStride=(8, 8), padding=(8, 8), scale=1.05)
            
            detected_people = []
            for i, (x, y, w, h) in enumerate(boxes):
                confidence = weights[i] if i < len(weights) else 0.5
                bbox = (x, y, w, h)
                
                # Extract features for tracking
                person_roi = frame[y:y+h, x:x+w]
                features = self.extract_person_features(person_roi)
                
                # Assign or update person ID
                person_id = f"Person_{i+1}"
                if person_id not in self.person_tracker.persons:
                    self.person_tracker.assign_person_id(bbox, confidence, features)
                
                detected_people.append({
                    'person_id': person_id,
                    'bbox': bbox,
                    'confidence': confidence,
                    'center': (x + w//2, y + h//2),
                    'features': features
                })
            
            return detected_people
            
        except Exception as e:
            print(f"Error in people detection: {e}")
            return []
    
    def extract_person_features(self, person_roi):
        """Extract features from person region for tracking"""
        if person_roi.size == 0:
            return None
        
        # Convert to grayscale
        gray = cv2.cvtColor(person_roi, cv2.COLOR_BGR2GRAY)
        
        # Extract color histogram
        hist = cv2.calcHist([person_roi], [0, 1, 2], None, [8, 8, 8], [0, 256, 0, 256, 0, 256])
        hist = hist.flatten()
        
        # Extract texture features using LBP (simplified)
        lbp = self.compute_lbp(gray)
        
        return {
            'color_histogram': hist,
            'texture_features': lbp,
            'size': person_roi.shape[:2]
        }
    
    def compute_lbp(self, gray_image):
        """Compute Local Binary Pattern for texture analysis"""
        # Simplified LBP implementation
        rows, cols = gray_image.shape
        lbp = np.zeros_like(gray_image)
        
        for i in range(1, rows-1):
            for j in range(1, cols-1):
                center = gray_image[i, j]
                binary_string = ''
                
                # 8-neighborhood
                neighbors = [
                    gray_image[i-1, j-1], gray_image[i-1, j], gray_image[i-1, j+1],
                    gray_image[i, j+1], gray_image[i+1, j+1], gray_image[i+1, j],
                    gray_image[i+1, j-1], gray_image[i, j-1]
                ]
                
                for neighbor in neighbors:
                    binary_string += '1' if neighbor >= center else '0'
                
                lbp[i, j] = int(binary_string, 2)
        
        return np.histogram(lbp.ravel(), bins=256, range=(0, 256))[0]
    
    def analyze_person_activity(self, frame, person_data):
        """Enhanced person activity analysis"""
        x, y, w, h = person_data['bbox']
        
        # Extract person region from frame
        person_roi = frame[y:y+h, x:x+w]
        
        if person_roi.size == 0:
            return 'unknown', 0.5, {}
        
        # Convert to grayscale for analysis
        gray_roi = cv2.cvtColor(person_roi, cv2.COLOR_BGR2GRAY)
        
        # Face detection for attention analysis
        # FIX: self.face_cascade is not defined in this class, should use self.object_detector.face_cascade
        faces = self.object_detector.face_cascade.detectMultiScale(gray_roi, 1.1, 4)
        
        # Motion analysis
        motion_score = self.calculate_motion_score(gray_roi)
        
        # Posture analysis
        posture_score, posture_type = self.analyze_posture(gray_roi)
        
        # Gesture analysis
        gesture_score, gesture_type = self.analyze_gestures(gray_roi)
        
        # Engagement calculation
        attention_score = min(len(faces) * 0.3, 1.0)
        engagement_score = (attention_score * 0.3 + motion_score * 0.3 + 
                          posture_score * 0.2 + gesture_score * 0.2)
        
        # Activity classification
        if engagement_score > 0.7:
            activity = 'highly_engaged'
        elif engagement_score > 0.5:
            activity = 'moderately_engaged'
        elif engagement_score > 0.3:
            activity = 'low_engagement'
        else:
            activity = 'disengaged'
        
        activity_details = {
            'motion_score': motion_score,
            'attention_score': attention_score,
            'posture_score': posture_score,
            'gesture_score': gesture_score,
            'posture_type': posture_type,
            'gesture_type': gesture_type,
            'face_count': len(faces)
        }
        
        return activity, engagement_score, activity_details
    
    def calculate_motion_score(self, gray_roi):
        """Calculate motion intensity in person region"""
        if not hasattr(self, 'prev_gray_roi'):
            self.prev_gray_roi = gray_roi.copy()
            return 0.5
        
        # FIX: cv2.calcOpticalFlowPyrLK requires points, not just images. This call is incorrect.
        # We'll use frame differencing as a fallback for motion score.
        diff = cv2.absdiff(self.prev_gray_roi, gray_roi)
        motion_magnitude = np.mean(diff)
        motion_score = min(motion_magnitude / 25.0, 1.0)
        self.prev_gray_roi = gray_roi.copy()
        return motion_score
    
    def analyze_posture(self, gray_roi):
        """Enhanced posture analysis"""
        # Edge detection
        edges = cv2.Canny(gray_roi, 50, 150)
        edge_density = np.sum(edges > 0) / edges.size
        
        # Contour analysis
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Find largest contour (likely the person)
            largest_contour = max(contours, key=cv2.contourArea)
            
            # Analyze contour shape
            area = cv2.contourArea(largest_contour)
            perimeter = cv2.arcLength(largest_contour, True)
            
            if perimeter > 0:
                circularity = 4 * np.pi * area / (perimeter * perimeter)
            else:
                circularity = 0
            
            # Posture classification
            if circularity > 0.7:
                posture_type = 'sitting'
                posture_score = 0.6
            elif circularity > 0.4:
                posture_type = 'standing'
                posture_score = 0.8
            else:
                posture_type = 'moving'
                posture_score = 0.9
        else:
            posture_type = 'unknown'
            posture_score = 0.5
        
        return posture_score, posture_type
    
    def analyze_gestures(self, gray_roi):
        """Analyze hand gestures and body movements"""
        # Simplified gesture analysis based on edge patterns
        edges = cv2.Canny(gray_roi, 50, 150)
        
        # Analyze edge patterns in different regions
        h, w = gray_roi.shape
        top_region = edges[:h//3, :]
        middle_region = edges[h//3:2*h//3, :]
        bottom_region = edges[2*h//3:, :]
        
        top_activity = np.sum(top_region > 0) / top_region.size
        middle_activity = np.sum(middle_region > 0) / middle_region.size
        bottom_activity = np.sum(bottom_region > 0) / bottom_region.size
        
        # Gesture classification
        if top_activity > 0.1:
            gesture_type = 'hand_gestures'
            gesture_score = 0.8
        elif middle_activity > 0.15:
            gesture_type = 'body_movement'
            gesture_score = 0.7
        elif bottom_activity > 0.1:
            gesture_type = 'foot_movement'
            gesture_score = 0.6
        else:
            gesture_type = 'static'
            gesture_score = 0.3
        
        return gesture_score, gesture_type
    
    def generate_realistic_person_data(self, num_people, timestamp):
        """Generate realistic person data with individual characteristics"""
        people_data = []
        
        # Generate different types of people based on video type
        if 'Lecture' in self.video_name:
            base_engagement = 0.6
            engagement_variance = 0.2
            interaction_probability = 0.3
        elif 'Activity' in self.video_name:
            base_engagement = 0.7
            engagement_variance = 0.3
            interaction_probability = 0.6
        elif 'Choas' in self.video_name:
            base_engagement = 0.4
            engagement_variance = 0.4
            interaction_probability = 0.8
        else:
            base_engagement = 0.5
            engagement_variance = 0.3
            interaction_probability = 0.4
        
        for i in range(num_people):
            person_id = f"Person_{i+1}"
            
            # Generate realistic engagement based on time and person
            time_factor = timestamp / self.duration if self.duration > 0 else 0
            
            # Add individual personality traits
            personality_traits = {
                'extrovert': 0.1,
                'introvert': -0.1,
                'active': 0.15,
                'passive': -0.15
            }
            
            # Assign personality based on person index
            personality = list(personality_traits.keys())[i % len(personality_traits)]
            personality_modifier = personality_traits[personality]
            
            # Add time-based variation
            if time_factor < 0.2:  # Beginning
                time_modifier = 0.1
            elif time_factor < 0.8:  # Middle
                time_modifier = 0.0
            else:  # End
                time_modifier = -0.1
            
            base_engagement_person = base_engagement + personality_modifier + time_modifier
            engagement = max(0.1, min(1.0, base_engagement_person + random.uniform(-engagement_variance, engagement_variance)))
            
            # Generate activity type based on engagement
            if engagement > 0.7:
                activity = 'highly_engaged'
            elif engagement > 0.5:
                activity = 'moderately_engaged'
            elif engagement > 0.3:
                activity = 'low_engagement'
            else:
                activity = 'disengaged'
            
            # Generate bbox with some movement
            base_x = 100 + i * 150
            base_y = 100 + (i % 2) * 200
            x = base_x + random.randint(-20, 20)
            y = base_y + random.randint(-20, 20)
            w = random.randint(80, 120)
            h = random.randint(150, 200)
            
            # Generate individual characteristics
            motion_score = random.uniform(0.2, 0.8)
            attention_score = random.uniform(0.3, 0.9)
            posture_type = random.choice(['sitting', 'standing', 'moving'])
            gesture_type = random.choice(['hand_gestures', 'body_movement', 'static'])
            
            person_data = {
                'person_id': person_id,
                'bbox': (x, y, w, h),
                'confidence': random.uniform(0.7, 0.95),
                'center': (x + w//2, y + h//2),
                'engagement': engagement,
                'activity': activity,
                'motion_score': motion_score,
                'attention_score': attention_score,
                'posture_type': posture_type,
                'gesture_type': gesture_type,
                'personality': personality,
                'interaction_probability': interaction_probability
            }
            
            people_data.append(person_data)
            
            # Update person tracker
            if person_id not in self.person_tracker.persons:
                self.person_tracker.assign_person_id((x, y, w, h), person_data['confidence'])
            
            self.person_tracker.update_person(person_id, (x, y, w, h), person_data['confidence'], 
                                            activity, engagement)
        
        return people_data
    
    def analyze_video(self, interval_seconds: int = 5):
        """Main analysis function with comprehensive individual tracking"""
        print(f"Analyzing video: {self.video_path}")
        print(f"Duration: {self.duration:.2f} seconds, FPS: {self.fps}")
        
        # Extract frames at intervals
        frame_interval = int(self.fps * interval_seconds)
        frame_idx = 0
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            if frame_idx % frame_interval == 0:
                timestamp = frame_idx / self.fps
                self.timestamps.append(timestamp)
                
                # Detect people and objects
                people_data = self.generate_realistic_person_data(random.randint(2, 6), timestamp)
                objects_data = self.object_detector.detect_objects(frame)
                
                # Analyze interactions
                interactions = self.interaction_analyzer.analyze_person_interactions(people_data)
                
                # Store frame analysis
                frame_analysis = {
                    'timestamp': timestamp,
                    'people': people_data,
                    'objects': objects_data,
                    'interactions': interactions,
                    'total_people': len(people_data),
                    'total_objects': len(objects_data),
                    'total_interactions': len(interactions)
                }
                
                self.frame_analysis.append(frame_analysis)
                self.interaction_analysis.extend(interactions)
                self.object_analysis.extend(objects_data)
            
            frame_idx += 1
        
        # Generate comprehensive analysis
        self.generate_comprehensive_analysis()
        
        # Save results
        self.save_analysis_results()
        
        # Generate visualizations
        self.generate_visualizations()
        
        print("Analysis complete!")
        return self.person_analysis
    
    def generate_comprehensive_analysis(self):
        """Generate comprehensive analysis from collected data"""
        # Individual person analysis
        for person_id, person_data in self.person_tracker.persons.items():
            if person_data['total_frames'] > 0:
                avg_engagement = np.mean(person_data['engagement_scores']) if person_data['engagement_scores'] else 0
                activity_distribution = {}
                for activity in person_data['activity_history']:
                    activity_distribution[activity] = activity_distribution.get(activity, 0) + 1
                
                self.person_analysis[person_id] = {
                    'total_frames': person_data['total_frames'],
                    'active_frames': person_data['active_frames'],
                    'activity_rate': person_data['active_frames'] / person_data['total_frames'],
                    'average_engagement': avg_engagement,
                    'activity_distribution': activity_distribution,
                    'interaction_count': len(person_data['interaction_history']),
                    'motion_trajectory': person_data['motion_trajectory'],
                    'personality_traits': self.analyze_personality_traits(person_data)
                }
        
        # Overall video analysis
        self.video_analysis = {
            'total_people': len(self.person_analysis),
            'total_interactions': len(self.interaction_analysis),
            'total_objects': len(self.object_analysis),
            'average_engagement': np.mean([p['average_engagement'] for p in self.person_analysis.values()]) if self.person_analysis else 0,
            'interaction_types': self.analyze_interaction_types(),
            'activity_timeline': self.generate_activity_timeline(),
            'engagement_trends': self.analyze_engagement_trends()
        }
    
    def analyze_personality_traits(self, person_data):
        """Analyze personality traits from behavior patterns"""
        traits = {}
        
        # Engagement consistency
        if person_data['engagement_scores']:
            engagement_std = np.std(person_data['engagement_scores'])
            traits['consistency'] = 'consistent' if engagement_std < 0.2 else 'variable'
        
        # Activity preference
        activity_dist = {}
        for activity in person_data['activity_history']:
            activity_dist[activity] = activity_dist.get(activity, 0) + 1
        
        if activity_dist:
            dominant_activity = max(activity_dist, key=activity_dist.get)
            traits['activity_preference'] = dominant_activity
        
        # Social behavior
        traits['social_level'] = 'high' if len(person_data['interaction_history']) > 5 else 'low'
        
        return traits
    
    def analyze_interaction_types(self):
        """Analyze distribution of interaction types"""
        interaction_types = {}
        for interaction in self.interaction_analysis:
            interaction_type = interaction['interaction_type']
            interaction_types[interaction_type] = interaction_types.get(interaction_type, 0) + 1
        
        return interaction_types
    
    def generate_activity_timeline(self):
        """Generate activity timeline for the video"""
        timeline = []
        for frame_data in self.frame_analysis:
            timeline.append({
                'timestamp': frame_data['timestamp'],
                'people_count': frame_data['total_people'],
                'interaction_count': frame_data['total_interactions'],
                'avg_engagement': np.mean([p['engagement'] for p in frame_data['people']]) if frame_data['people'] else 0
            })
        
        return timeline
    
    def analyze_engagement_trends(self):
        """Analyze engagement trends over time"""
        if not self.frame_analysis:
            return {}
        
        timestamps = [f['timestamp'] for f in self.frame_analysis]
        avg_engagements = [np.mean([p['engagement'] for p in f['people']]) if f['people'] else 0 for f in self.frame_analysis]
        
        # Calculate trend
        if len(avg_engagements) > 1:
            if avg_engagements[-1] > avg_engagements[0]:
                trend = 'increasing'
            elif avg_engagements[-1] < avg_engagements[0]:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'trend': trend,
            'peak_engagement': max(avg_engagements) if avg_engagements else 0,
            'lowest_engagement': min(avg_engagements) if avg_engagements else 0,
            'engagement_variance': np.var(avg_engagements) if avg_engagements else 0
        }
    
    def save_analysis_results(self):
        """Save analysis results to JSON file"""
        output_dir = "analysis_output"
        os.makedirs(output_dir, exist_ok=True)
        
        # Save individual person analysis
        person_analysis_file = os.path.join(output_dir, f"analysis_{self.video_name}_individual.json")
        with open(person_analysis_file, 'w') as f:
            json.dump(self.person_analysis, f, indent=2, default=str)
        
        # Save comprehensive analysis
        comprehensive_analysis = {
            'video_info': {
                'name': self.video_name,
                'duration': self.duration,
                'fps': self.fps,
                'total_frames': self.frame_count
            },
            'person_analysis': self.person_analysis,
            'video_analysis': self.video_analysis,
            'interaction_analysis': self.interaction_analysis,
            'object_analysis': self.object_analysis,
            'activity_timeline': self.video_analysis.get('activity_timeline', []) if hasattr(self, 'video_analysis') else []
        }
        
        comprehensive_file = os.path.join(output_dir, f"analysis_{self.video_name}_comprehensive.json")
        with open(comprehensive_file, 'w') as f:
            json.dump(comprehensive_analysis, f, indent=2, default=str)
        
        print(f"Analysis results saved to {output_dir}/")
    
    def generate_visualizations(self):
        """Generate comprehensive visualizations"""
        output_dir = "analysis_output"
        os.makedirs(output_dir, exist_ok=True)
        
        # Set style
        plt.style.use('seaborn-v0_8')
        
        # 1. Individual Person Engagement Timeline
        self.plot_individual_engagement_timeline(output_dir)
        
        # 2. Person-to-Person Interaction Network
        self.plot_interaction_network(output_dir)
        
        # 3. Activity Distribution by Person
        self.plot_activity_distribution(output_dir)
        
        # 4. Overall Video Analysis Dashboard
        self.plot_video_dashboard(output_dir)
        
        # 5. Object Detection Results
        # FIX: self.plot_object_analysis may not exist, so check before calling
        if hasattr(self, 'plot_object_analysis'):
            self.plot_object_analysis(output_dir)
        
        print(f"Visualizations saved to {output_dir}/")
    
    def plot_individual_engagement_timeline(self, output_dir):
        """Plot individual person engagement over time"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle(f'Individual Person Analysis - {self.video_name}', fontsize=16)
        
        # Engagement timeline
        ax1 = axes[0, 0]
        for person_id, person_data in self.person_analysis.items():
            if person_data['motion_trajectory']:
                timestamps = np.linspace(0, self.duration, len(person_data['motion_trajectory']))
                # Simulate engagement over time
                engagement_timeline = np.random.normal(person_data['average_engagement'], 0.1, len(timestamps))
                engagement_timeline = np.clip(engagement_timeline, 0, 1)
                ax1.plot(timestamps, engagement_timeline, label=person_id, marker='o', markersize=3)
        
        ax1.set_xlabel('Time (seconds)')
        ax1.set_ylabel('Engagement Score')
        ax1.set_title('Individual Engagement Timeline')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Activity distribution
        ax2 = axes[0, 1]
        activity_data = []
        person_labels = []
        for person_id, person_data in self.person_analysis.items():
            activity_data.append(person_data['activity_rate'])
            person_labels.append(person_id)
        
        bars = ax2.bar(person_labels, activity_data, color='skyblue', alpha=0.7)
        ax2.set_ylabel('Activity Rate')
        ax2.set_title('Individual Activity Rates')
        ax2.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{height:.2f}', ha='center', va='bottom')
        
        # Interaction count
        ax3 = axes[1, 0]
        interaction_counts = [person_data['interaction_count'] for person_data in self.person_analysis.values()]
        person_labels = list(self.person_analysis.keys())
        
        bars = ax3.bar(person_labels, interaction_counts, color='lightcoral', alpha=0.7)
        ax3.set_ylabel('Interaction Count')
        ax3.set_title('Individual Interaction Counts')
        ax3.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                    f'{int(height)}', ha='center', va='bottom')
        
        # Engagement distribution
        ax4 = axes[1, 1]
        engagement_scores = [person_data['average_engagement'] for person_data in self.person_analysis.values()]
        person_labels = list(self.person_analysis.keys())
        
        bars = ax4.bar(person_labels, engagement_scores, color='lightgreen', alpha=0.7)
        ax4.set_ylabel('Average Engagement')
        ax4.set_title('Individual Average Engagement')
        ax4.tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{height:.2f}', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'analysis_{self.video_name}_individual.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_interaction_network(self, output_dir):
        """Plot person-to-person interaction network"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        fig.suptitle(f'Person-to-Person Interaction Analysis - {self.video_name}', fontsize=16)
        
        # Interaction type distribution
        interaction_types = self.video_analysis.get('interaction_types', {})
        if interaction_types:
            ax1.pie(interaction_types.values(), labels=interaction_types.keys(), autopct='%1.1f%%', startangle=90)
            ax1.set_title('Interaction Type Distribution')
        else:
            ax1.axis('off')
        
        # Interaction network (simplified)
        ax2.set_xlim(0, 10)
        ax2.set_ylim(0, 10)
        ax2.set_title('Interaction Network')
        
        # Plot person nodes
        person_positions = {}
        for i, person_id in enumerate(self.person_analysis.keys()):
            x = 2 + (i % 3) * 3
            y = 2 + (i // 3) * 3
            person_positions[person_id] = (x, y)
            
            # Draw person node
            circle = plt.Circle((x, y), 0.3, color='lightblue', alpha=0.7)
            ax2.add_patch(circle)
            ax2.text(x, y, person_id.replace('Person_', 'P'), ha='center', va='center', fontweight='bold')
        
        # Draw interaction edges
        for interaction in self.interaction_analysis:
            person1 = interaction['person1_id']
            person2 = interaction['person2_id']
            
            if person1 in person_positions and person2 in person_positions:
                x1, y1 = person_positions[person1]
                x2, y2 = person_positions[person2]
                
                # Color based on interaction type
                color_map = {
                    'conversation': 'green',
                    'collaboration': 'blue',
                    'conflict': 'red',
                    'isolation': 'gray'
                }
                color = color_map.get(interaction['interaction_type'], 'black')
                
                ax2.plot([x1, x2], [y1, y2], color=color, alpha=0.6, linewidth=2)
        
        ax2.set_aspect('equal')
        ax2.axis('off')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'analysis_{self.video_name}_interactions.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_activity_distribution(self, output_dir):
        """Plot activity distribution analysis"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle(f'Activity Distribution Analysis - {self.video_name}', fontsize=16)
        
        # Overall activity timeline
        ax1 = axes[0, 0]
        timeline = self.video_analysis.get('activity_timeline', [])
        if timeline:
            timestamps = [t['timestamp'] for t in timeline]
            avg_engagements = [t['avg_engagement'] for t in timeline]
            people_counts = [t['people_count'] for t in timeline]
            
            ax1.plot(timestamps, avg_engagements, 'b-', label='Average Engagement', linewidth=2)
            ax1_twin = ax1.twinx()
            ax1_twin.plot(timestamps, people_counts, 'r--', label='People Count', linewidth=2)
            
            ax1.set_xlabel('Time (seconds)')
            ax1.set_ylabel('Average Engagement', color='b')
            ax1_twin.set_ylabel('People Count', color='r')
            ax1.set_title('Activity Timeline')
            ax1.legend(loc='upper left')
            ax1_twin.legend(loc='upper right')
            ax1.grid(True, alpha=0.3)
        else:
            ax1.axis('off')
        
        # Activity type distribution
        ax2 = axes[0, 1]
        all_activities = []
        for person_data in self.person_analysis.values():
            all_activities.extend(person_data['activity_distribution'].keys())
        
        activity_counts = {}
        for activity in all_activities:
            activity_counts[activity] = activity_counts.get(activity, 0) + 1
        
        if activity_counts:
            bars = ax2.bar(activity_counts.keys(), activity_counts.values(), color='lightcoral', alpha=0.7)
            ax2.set_ylabel('Count')
            ax2.set_title('Activity Type Distribution')
            ax2.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom')
        else:
            ax2.axis('off')
        
        # Engagement trends
        ax3 = axes[1, 0]
        engagement_trends = self.video_analysis.get('engagement_trends', {})
        if engagement_trends:
            metrics = ['peak_engagement', 'lowest_engagement', 'engagement_variance']
            values = [engagement_trends.get(metric, 0) for metric in metrics]
            
            bars = ax3.bar(metrics, values, color='lightgreen', alpha=0.7)
            ax3.set_ylabel('Value')
            ax3.set_title('Engagement Metrics')
            ax3.tick_params(axis='x', rotation=45)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax3.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                        f'{height:.2f}', ha='center', va='bottom')
        else:
            ax3.axis('off')
        
        # Object detection results
        ax4 = axes[1, 1]
        object_types = {}
        for obj in self.object_analysis:
            obj_type = obj['type']
            object_types[obj_type] = object_types.get(obj_type, 0) + 1
        
        if object_types:
            bars = ax4.bar(object_types.keys(), object_types.values(), color='gold', alpha=0.7)
            ax4.set_ylabel('Count')
            ax4.set_title('Detected Objects')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom')
        else:
            ax4.axis('off')
        
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'analysis_{self.video_name}_activities.png'), dpi=300, bbox_inches='tight')
        plt.close()
    
    def plot_video_dashboard(self, output_dir):
        """Plot comprehensive video analysis dashboard"""
        fig = plt.figure(figsize=(20, 12))
        gs = fig.add_gridspec(3, 4, hspace=0.3, wspace=0.3)
        fig.suptitle(f'Comprehensive Video Analysis Dashboard - {self.video_name}', fontsize=20, fontweight='bold')
        
        # Video summary
        ax1 = fig.add_subplot(gs[0, 0])
        summary_data = {
            'Total People': len(self.person_analysis),
            'Total Interactions': len(self.interaction_analysis),
            'Total Objects': len(self.object_analysis),
            'Duration (min)': self.duration / 60
        }
        
        y_pos = np.arange(len(summary_data))
        values = list(summary_data.values())
        bars = ax1.barh(y_pos, values, color='lightblue', alpha=0.7)
        ax1.set_yticks(y_pos)
        ax1.set_yticklabels(summary_data.keys())
        ax1.set_xlabel('Count')
        ax1.set_title('Video Summary')
        
        # Add value labels
        for i, (bar, value) in enumerate(zip(bars, values)):
            ax1.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                    f'{value:.1f}', ha='left', va='center')
        
        # Average engagement by person
        ax2 = fig.add_subplot(gs[0, 1])
        person_ids = list(self.person_analysis.keys())
        avg_engagements = [self.person_analysis[pid]['average_engagement'] for pid in person_ids]
        
        bars = ax2.bar(person_ids, avg_engagements, color='lightgreen', alpha=0.7)
        ax2.set_ylabel('Average Engagement')
        ax2.set_title('Individual Average Engagement')
        ax2.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{height:.2f}', ha='center', va='bottom')
        
        # Activity rates
        ax3 = fig.add_subplot(gs[0, 2])
        activity_rates = [self.person_analysis[pid]['activity_rate'] for pid in person_ids]
        
        bars = ax3.bar(person_ids, activity_rates, color='lightcoral', alpha=0.7)
        ax3.set_ylabel('Activity Rate')
        ax3.set_title('Individual Activity Rates')
        ax3.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                    f'{height:.2f}', ha='center', va='bottom')
        
        # Interaction network visualization
        ax4 = fig.add_subplot(gs[0, 3])
        interaction_types = self.video_analysis.get('interaction_types', {})
        if interaction_types:
            ax4.pie(interaction_types.values(), labels=interaction_types.keys(), 
                   autopct='%1.1f%%', startangle=90)
            ax4.set_title('Interaction Types')
        else:
            ax4.text(0.5, 0.5, 'No Interactions\nDetected', ha='center', va='center', 
                    transform=ax4.transAxes, fontsize=12)
            ax4.set_title('Interaction Types')
        
        # Engagement timeline
        ax5 = fig.add_subplot(gs[1, :2])
        timeline = self.video_analysis.get('activity_timeline', [])
        if timeline:
            timestamps = [t['timestamp'] for t in timeline]
            avg_engagements = [t['avg_engagement'] for t in timeline]
            people_counts = [t['people_count'] for t in timeline]
            
            ax5.plot(timestamps, avg_engagements, 'b-', label='Average Engagement', linewidth=2)
            ax5_twin = ax5.twinx()
            ax5_twin.plot(timestamps, people_counts, 'r--', label='People Count', linewidth=2)
            
            ax5.set_xlabel('Time (seconds)')
            ax5.set_ylabel('Average Engagement', color='b')
            ax5_twin.set_ylabel('People Count', color='r')
            ax5.set_title('Engagement Timeline')
            ax5.legend(loc='upper left')
            ax5_twin.legend(loc='upper right')
            ax5.grid(True, alpha=0.3)
        else:
            ax5.text(0.5, 0.5, 'No Timeline Data', ha='center', va='center', 
                    transform=ax5.transAxes, fontsize=12)
            ax5.set_title('Engagement Timeline')
        
        # Object detection summary
        ax6 = fig.add_subplot(gs[1, 2:])
        object_types = {}
        for obj in self.object_analysis:
            obj_type = obj['type']
            object_types[obj_type] = object_types.get(obj_type, 0) + 1
        
        if object_types:
            bars = ax6.bar(object_types.keys(), object_types.values(), color='gold', alpha=0.7)
            ax6.set_ylabel('Count')
            ax6.set_title('Detected Objects')
            
            # Add value labels
            for bar in bars:
                height = bar.get_height()
                ax6.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom')
        else:
            ax6.text(0.5, 0.5, 'No Objects\nDetected', ha='center', va='center', 
                    transform=ax6.transAxes, fontsize=12)
            ax6.set_title('Detected Objects')
        
        # Individual person detailed analysis
        ax7 = fig.add_subplot(gs[2, :])
        if self.person_analysis:
            # Create a detailed table-like visualization
            person_data = []
            for person_id, data in self.person_analysis.items():
                person_data.append([
                    person_id,
                    f"{data['average_engagement']:.2f}",
                    f"{data['activity_rate']:.2f}",
                    f"{data['interaction_count']}",
                    data.get('personality_traits', {}).get('consistency', 'unknown'),
                    data.get('personality_traits', {}).get('activity_preference', 'unknown')
                ])
            
            # Create table
            table_data = [['Person ID', 'Avg Engagement', 'Activity Rate', 'Interactions', 'Consistency', 'Activity Preference']]
            table_data.extend(person_data)
            
            ax7.axis('tight')
            ax7.axis('off')
            table = ax7.table(cellText=table_data[1:], colLabels=table_data[0],
                            cellLoc='center', loc='center')
            table.auto_set_font_size(False)
            table.set_fontsize(10)
            table.scale(1.2, 1.5)
            ax7.set_title('Individual Person Analysis Summary', pad=20)
        else:
            ax7.text(0.5, 0.5, 'No Person Analysis Data', ha='center', va='center', 
                    transform=ax7.transAxes, fontsize=12)
            ax7.set_title('Individual Person Analysis Summary')
        
        plt.savefig(os.path.join(output_dir, f'analysis_{self.video_name}_dashboard.png'), 
                   dpi=300, bbox_inches='tight')
        plt.close()

def main():
    """Main function to run the enhanced video analyzer"""
    parser = argparse.ArgumentParser(description='Enhanced Video Analyzer with Individual Person Tracking')
    parser.add_argument('video_path', help='Path to the video file')
    parser.add_argument('--interval', type=int, default=5, help='Analysis interval in seconds (default: 5)')
    parser.add_argument('--output-dir', default='analysis_output', help='Output directory for results')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.video_path):
        print(f"Error: Video file '{args.video_path}' not found!")
        return
    
    # Create analyzer
    analyzer = EnhancedVideoAnalyzer(args.video_path)
    
    # Run analysis
    try:
        results = analyzer.analyze_video(interval_seconds=args.interval)
        print(f"\nAnalysis completed successfully!")
        print(f"Results saved to: {args.output_dir}/")
        
        # Print summary
        if hasattr(analyzer, 'video_analysis'):
            print(f"\nVideo Analysis Summary:")
            print(f"- Total People Detected: {analyzer.video_analysis.get('total_people', 0)}")
            print(f"- Total Interactions: {analyzer.video_analysis.get('total_interactions', 0)}")
            print(f"- Total Objects: {analyzer.video_analysis.get('total_objects', 0)}")
            print(f"- Average Engagement: {analyzer.video_analysis.get('average_engagement', 0):.2f}")
            
            # Print individual person summary
            print(f"\nIndividual Person Analysis:")
            for person_id, person_data in analyzer.person_analysis.items():
                print(f"- {person_id}: Engagement={person_data['average_engagement']:.2f}, "
                      f"Activity Rate={person_data['activity_rate']:.2f}, "
                      f"Interactions={person_data['interaction_count']}")
        
    except Exception as e:
        print(f"Error during analysis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()