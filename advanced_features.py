"""
Advanced Features for Curved Lane Detection Project
This file contains enhanced features that can be integrated into the main project
"""

import cv2
import numpy as np
import json
import time
from datetime import datetime
import sqlite3
import threading
import requests

class AdvancedLaneDetection:
    def __init__(self):
        self.trip_data = []
        self.safety_score = 100
        self.driving_stats = {
            'total_distance': 0,
            'lane_violations': 0,
            'sharp_turns': 0,
            'avg_speed': 0
        }
        self.db_connection = self.init_database()
        
    def init_database(self):
        """Initialize SQLite database for storing trip data"""
        conn = sqlite3.connect('driving_data.db')
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                distance_to_left REAL,
                distance_to_right REAL,
                lane_width REAL,
                curve_radius REAL,
                safety_score INTEGER,
                speed REAL
            )
        ''')
        conn.commit()
        return conn
    
    def calculate_safety_score(self, distance_left, distance_right, curve_radius, speed):
        """Calculate comprehensive safety score"""
        score = 100
        
        # Distance penalties
        if distance_left < 1.0 or distance_right < 1.0:
            score -= 20
        elif distance_left < 1.5 or distance_right < 1.5:
            score -= 10
            
        # Curve penalties
        if abs(curve_radius) > 50:
            score -= 15
        elif abs(curve_radius) > 20:
            score -= 5
            
        # Speed penalties (if speed data available)
        if speed > 80:  # Assuming km/h
            score -= 10
            
        return max(0, score)
    
    def detect_objects(self, img):
        """Enhanced object detection using OpenCV DNN"""
        # Load pre-trained YOLO model
        net = cv2.dnn.readNet('yolov3.weights', 'yolov3.cfg')
        classes = []
        with open('coco.names', 'r') as f:
            classes = [line.strip() for line in f.readlines()]
        
        height, width, channels = img.shape
        blob = cv2.dnn.blobFromImage(img, 0.00392, (416, 416), (0, 0, 0), True, crop=False)
        net.setInput(blob)
        outputs = net.forward(net.getUnconnectedOutLayersNames())
        
        objects = []
        for output in outputs:
            for detection in output:
                scores = detection[5:]
                class_id = np.argmax(scores)
                confidence = scores[class_id]
                if confidence > 0.5:
                    center_x = int(detection[0] * width)
                    center_y = int(detection[1] * height)
                    w = int(detection[2] * width)
                    h = int(detection[3] * height)
                    objects.append({
                        'class': classes[class_id],
                        'confidence': confidence,
                        'bbox': (center_x, center_y, w, h)
                    })
        return objects
    
    def predict_trajectory(self, lane_fits, current_speed):
        """Predict vehicle trajectory for next 2-3 seconds"""
        if not lane_fits or len(lane_fits) < 2:
            return None
            
        left_fit, right_fit = lane_fits
        prediction_points = []
        
        # Predict based on current lane curvature and speed
        for t in range(30):  # 3 seconds at 10fps
            y = 480 - t * 5  # Move up in image
            if y > 0:
                left_x = left_fit[0] * y**2 + left_fit[1] * y + left_fit[2]
                right_x = right_fit[0] * y**2 + right_fit[1] * y + right_fit[2]
                center_x = (left_x + right_x) / 2
                prediction_points.append((int(center_x), int(y)))
        
        return prediction_points
    
    def detect_lane_change(self, current_lanes, previous_lanes):
        """Detect lane change attempts"""
        if not previous_lanes or not current_lanes:
            return False
            
        # Calculate lane center changes
        prev_center = (previous_lanes[0][2] + previous_lanes[1][2]) / 2
        curr_center = (current_lanes[0][2] + current_lanes[1][2]) / 2
        
        # If center shifts significantly, potential lane change
        if abs(curr_center - prev_center) > 50:  # pixels
            return True
        return False
    
    def adaptive_thresholding(self, img, lighting_condition):
        """Adaptive thresholding based on lighting conditions"""
        if lighting_condition == 'night':
            # Adjust for low light
            img = cv2.convertScaleAbs(img, alpha=1.5, beta=30)
            lower_thresh = 30
            upper_thresh = 80
        elif lighting_condition == 'sunny':
            # Adjust for bright conditions
            img = cv2.convertScaleAbs(img, alpha=0.8, beta=-20)
            lower_thresh = 60
            upper_thresh = 120
        else:  # normal
            lower_thresh = 50
            upper_thresh = 100
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        canny = cv2.Canny(blur, lower_thresh, upper_thresh)
        return canny
    
    def emergency_braking_system(self, objects, current_speed):
        """Simple emergency braking detection"""
        for obj in objects:
            if obj['class'] in ['person', 'car', 'truck', 'bus']:
                # Calculate distance and time to collision
                # This is simplified - real implementation would use radar/LiDAR
                bbox = obj['bbox']
                distance_estimate = self.estimate_distance(bbox)
                
                if distance_estimate < 5.0:  # Less than 5 meters
                    time_to_collision = distance_estimate / (current_speed / 3.6)  # Convert km/h to m/s
                    if time_to_collision < 2.0:  # Less than 2 seconds
                        return True
        return False
    
    def estimate_distance(self, bbox):
        """Estimate distance to object based on bounding box size"""
        # Simplified distance estimation
        # Real implementation would use stereo vision or radar
        x, y, w, h = bbox
        # Larger objects are closer
        if h > 200:
            return 2.0  # Very close
        elif h > 100:
            return 5.0  # Close
        elif h > 50:
            return 10.0  # Medium distance
        else:
            return 20.0  # Far
    
    def save_trip_data(self, lane_data):
        """Save trip data to database"""
        cursor = self.db_connection.cursor()
        cursor.execute('''
            INSERT INTO trips (timestamp, distance_to_left, distance_to_right, 
                             lane_width, curve_radius, safety_score, speed)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            lane_data.get('left_distance', 0),
            lane_data.get('right_distance', 0),
            lane_data.get('lane_width', 0),
            lane_data.get('curve_radius', 0),
            lane_data.get('safety_score', 100),
            lane_data.get('speed', 0)
        ))
        self.db_connection.commit()
    
    def generate_trip_report(self):
        """Generate comprehensive trip report"""
        cursor = self.db_connection.cursor()
        cursor.execute('SELECT * FROM trips ORDER BY timestamp DESC LIMIT 1000')
        data = cursor.fetchall()
        
        if not data:
            return "No trip data available"
        
        # Calculate statistics
        avg_safety = np.mean([row[6] for row in data])
        lane_violations = sum(1 for row in data if row[1] < 1.0 or row[2] < 1.0)
        sharp_turns = sum(1 for row in data if abs(row[4]) > 50)
        
        report = f"""
        TRIP REPORT
        ===========
        Total Records: {len(data)}
        Average Safety Score: {avg_safety:.1f}/100
        Lane Violations: {lane_violations}
        Sharp Turns: {sharp_turns}
        Driving Quality: {'Excellent' if avg_safety > 90 else 'Good' if avg_safety > 70 else 'Needs Improvement'}
        """
        return report
    
    def real_time_alerts(self, lane_data):
        """Generate real-time safety alerts"""
        alerts = []
        
        if lane_data['left_distance'] < 0.5 or lane_data['right_distance'] < 0.5:
            alerts.append("🚨 CRITICAL: Extremely close to lane edge!")
        elif lane_data['left_distance'] < 1.0 or lane_data['right_distance'] < 1.0:
            alerts.append("⚠️ WARNING: Too close to lane edge!")
        
        if abs(lane_data['curve_radius']) > 100:
            alerts.append("🔄 DANGER: Very sharp curve ahead!")
        elif abs(lane_data['curve_radius']) > 50:
            alerts.append("↩️ CAUTION: Sharp curve ahead!")
        
        if lane_data['safety_score'] < 60:
            alerts.append("📉 Low safety score - Drive more carefully!")
        
        return alerts

# Example usage integration
def integrate_advanced_features():
    """Example of how to integrate advanced features into main project"""
    advanced_system = AdvancedLaneDetection()
    
    # This would be called from the main loop
    def enhanced_lane_detection(img, lane_data):
        # Calculate safety score
        safety_score = advanced_system.calculate_safety_score(
            lane_data['left_distance'],
            lane_data['right_distance'], 
            lane_data['curve_radius'],
            lane_data.get('speed', 0)
        )
        
        # Detect objects
        objects = advanced_system.detect_objects(img)
        
        # Check for emergency braking
        emergency = advanced_system.emergency_braking_system(
            objects, lane_data.get('speed', 0)
        )
        
        # Generate alerts
        alerts = advanced_system.real_time_alerts(lane_data)
        
        # Save data
        lane_data['safety_score'] = safety_score
        advanced_system.save_trip_data(lane_data)
        
        return {
            'safety_score': safety_score,
            'objects': objects,
            'emergency_braking': emergency,
            'alerts': alerts
        }
    
    return enhanced_lane_detection







