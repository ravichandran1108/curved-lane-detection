import numpy as np
import cv2
import utils
import sqlite3
import json
import time
from datetime import datetime
import threading
from unique_features import integrate_unique_features
from professional_ui import ProfessionalUI

# Advanced Features Class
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
        self.previous_lanes = None
        self.frame_count = 0
        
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
                speed REAL,
                lane_change_detected INTEGER
            )
        ''')
        conn.commit()
        return conn
    
    def calculate_safety_score(self, distance_left, distance_right, curve_radius, speed=0):
        """Calculate comprehensive safety score"""
        score = 100
        
        # Distance penalties
        if distance_left < 0.5 or distance_right < 0.5:
            score -= 30
        elif distance_left < 1.0 or distance_right < 1.0:
            score -= 20
        elif distance_left < 1.5 or distance_right < 1.5:
            score -= 10
            
        # Curve penalties
        if abs(curve_radius) > 100:
            score -= 20
        elif abs(curve_radius) > 50:
            score -= 15
        elif abs(curve_radius) > 20:
            score -= 5
            
        # Speed penalties (if speed data available)
        if speed > 80:  # Assuming km/h
            score -= 10
            
        return max(0, score)
    
    def detect_lane_change(self, current_lanes):
        """Detect lane change attempts"""
        if not self.previous_lanes or not current_lanes:
            self.previous_lanes = current_lanes
            return False
            
        # Calculate lane center changes
        prev_center = (self.previous_lanes[0][2] + self.previous_lanes[1][2]) / 2
        curr_center = (current_lanes[0][2] + current_lanes[1][2]) / 2
        
        # If center shifts significantly, potential lane change
        if abs(curr_center - prev_center) > 50:  # pixels
            self.previous_lanes = current_lanes
            return True
        self.previous_lanes = current_lanes
        return False
    
    def predict_trajectory(self, lane_fits, current_speed=0):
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
    
    def save_trip_data(self, lane_data):
        """Save trip data to database"""
        cursor = self.db_connection.cursor()
        cursor.execute('''
            INSERT INTO trips (timestamp, distance_to_left, distance_to_right, 
                             lane_width, curve_radius, safety_score, speed, lane_change_detected)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            datetime.now().isoformat(),
            lane_data.get('left_distance', 0),
            lane_data.get('right_distance', 0),
            lane_data.get('lane_width', 0),
            lane_data.get('curve_radius', 0),
            lane_data.get('safety_score', 100),
            lane_data.get('speed', 0),
            lane_data.get('lane_change', 0)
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
        lane_changes = sum(1 for row in data if row[8] == 1)
        
        report = f"""
        🚗 ADVANCED TRIP REPORT 🚗
        =========================
        Total Records: {len(data)}
        Average Safety Score: {avg_safety:.1f}/100
        Lane Violations: {lane_violations}
        Sharp Turns: {sharp_turns}
        Lane Changes: {lane_changes}
        Driving Quality: {'🏆 Excellent' if avg_safety > 90 else '✅ Good' if avg_safety > 70 else '⚠️ Needs Improvement'}
        """
        return report

# Initialize advanced system
advanced_system = AdvancedLaneDetection()

# Initialize unique features system
enhanced_processing, unique_system = integrate_unique_features()

# Initialize professional UI
ui = ProfessionalUI()

cameraFeed= False
videoPath = r"D:\project\mlproject\All-Computer-Vision-Projects-with-ML-DL-main\CurvedLaneDetection\project_video.mp4"
cameraNo = 0
frameWidth = 640
frameHeight = 480

if cameraFeed:intialTracbarVals = [24,55,12,100] #  #wT,hT,wB,hB
else:intialTracbarVals = [42,63,14,87]   #wT,hT,wB,hB

if cameraFeed:
    cap = cv2.VideoCapture(cameraNo)
    cap.set(3, frameWidth)
    cap.set(4, frameHeight)
else:
    cap = cv2.VideoCapture(videoPath)
count = 0
noOfArrayValues = 10
global arrayCurve, arrayCounter
arrayCounter = 0
arrayCurve = np.zeros([noOfArrayValues])
myVals=[]
utils.initializeTrackbars(intialTracbarVals)

while True:
    success, img = cap.read()
    if not success:
        print("Failed to read from camera")
        break
    #img = cv2.imread('test3.jpg')
    if cameraFeed== False:img = cv2.resize(img, (frameWidth, frameHeight), None)
    imgWarpPoints = img.copy()
    imgFinal = img.copy()
    imgCanny = img.copy()

    imgUndis = utils.undistort(img)
    imgThres,imgCanny,imgColor = utils.thresholding(imgUndis)
    src = utils.valTrackbars()
    imgWarp = utils.perspective_warp(imgThres, dst_size=(frameWidth, frameHeight), src=src)
    imgWarpPoints = utils.drawPoints(imgWarpPoints, src)
    imgSliding, curves, lanes, ploty = utils.sliding_window(imgWarp, draw_windows=True)

    try:
        curverad =utils.get_curve(imgFinal, curves[0], curves[1])
        lane_curve = np.mean([curverad[0], curverad[1]])
        imgFinal = utils.draw_lanes(img, curves[0], curves[1],frameWidth,frameHeight,src=src)
        
        # Calculate exact distances to lanes
        dist_left, dist_right, lane_width, vehicle_offset = utils.calculate_lane_distances(imgFinal, lanes[0], lanes[1])
        
        # Advanced Features Integration
        # Calculate safety score
        safety_score = advanced_system.calculate_safety_score(dist_left, dist_right, lane_curve)
        
        # Detect lane change
        lane_change_detected = advanced_system.detect_lane_change(lanes)
        
        # Predict trajectory
        trajectory_points = advanced_system.predict_trajectory(lanes)
        
        # Store distance information globally for display
        global lane_distances
        lane_distances = {
            'left': dist_left,
            'right': dist_right, 
            'width': lane_width,
            'offset': vehicle_offset,
            'safety_score': safety_score,
            'lane_change': lane_change_detected,
            'trajectory': trajectory_points
        }
        
        # Save trip data every 10 frames
        if count % 10 == 0:
            trip_data = {
                'left_distance': dist_left,
                'right_distance': dist_right,
                'lane_width': lane_width,
                'curve_radius': lane_curve,
                'safety_score': safety_score,
                'speed': 0,  # Would integrate with speed sensor
                'lane_change': 1 if lane_change_detected else 0
            }
            advanced_system.save_trip_data(trip_data)
            
            # Process unique features every 30 frames
            if count % 30 == 0:
                unique_results = enhanced_processing(img, trip_data)
                
                # Store unique features data
                global unique_features_data
                unique_features_data = unique_results

        ## Average
        currentCurve = lane_curve // 50
        if  int(np.sum(arrayCurve)) == 0:averageCurve = currentCurve
        else:
            averageCurve = np.sum(arrayCurve) // arrayCurve.shape[0]
        if abs(averageCurve-currentCurve) >200: arrayCurve[arrayCounter] = averageCurve
        else :arrayCurve[arrayCounter] = currentCurve
        arrayCounter +=1
        if arrayCounter >=noOfArrayValues : arrayCounter=0

    except:
        lane_curve=00
        lane_distances = {'left': 0, 'right': 0, 'width': 0, 'offset': 0, 'safety_score': 100, 'lane_change': False, 'trajectory': None}
        pass

    # Use professional UI instead of cluttered overlay
    imgFinal = ui.create_minimal_overlay(imgFinal, lane_distances)
    
    # Draw trajectory prediction (subtle cyan line)
    if 'trajectory' in lane_distances and lane_distances['trajectory']:
        trajectory_points = lane_distances['trajectory']
        for i, point in enumerate(trajectory_points):
            if i < len(trajectory_points) - 1:
                cv2.line(imgFinal, point, trajectory_points[i+1], (0, 255, 255), 2)
            cv2.circle(imgFinal, point, 2, (0, 255, 255), -1)

    imgThres = cv2.cvtColor(imgThres,cv2.COLOR_GRAY2BGR)
    imgBlank = np.zeros_like(img)
    imgStacked = utils.stackImages(0.7, ([img,imgUndis,imgWarpPoints],
                                         [imgColor, imgCanny, imgThres],
                                         [imgWarp,imgSliding,imgFinal]
                                         ))

    # Create detailed info panel
    info_panel = imgFinal.copy()
    unique_data = unique_features_data if 'unique_features_data' in globals() else None
    info_panel = ui.create_info_panel(info_panel, lane_distances, unique_data)
    
    cv2.imshow("🔍 Processing Pipeline", imgStacked)
    cv2.imshow("🚗 Lane Detection - Main View", imgFinal)
    cv2.imshow("📊 Detailed Information Panel", info_panel)
    
    # Show trip report every 1000 frames
    if count % 1000 == 0 and count > 0:
        report = advanced_system.generate_trip_report()
        print(report)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

# Generate final trip report
print("\n" + "="*50)
print("FINAL TRIP REPORT")
print("="*50)
final_report = advanced_system.generate_trip_report()
print(final_report)
print("="*50)