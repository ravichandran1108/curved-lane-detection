"""
🚀 DEMO: Unique Features Showcase 🚀
This script demonstrates all the unique and innovative features
"""

import cv2
import numpy as np
import time
import json
from unique_features import integrate_unique_features

def create_demo_video():
    """Create a demo video showcasing unique features"""
    cap = cv2.VideoCapture(0)  # Use camera or video file
    
    # Initialize unique features
    enhanced_processing, unique_system = integrate_unique_features()
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        frame_count += 1
        
        # Create demo lane data (simulated)
        demo_lane_data = {
            'left_distance': 1.2 + np.sin(frame_count * 0.1) * 0.3,
            'right_distance': 1.3 + np.cos(frame_count * 0.1) * 0.2,
            'lane_width': 3.5,
            'curve_radius': 50 + np.sin(frame_count * 0.05) * 30,
            'safety_score': 85 + np.sin(frame_count * 0.02) * 10,
            'speed': 60 + np.sin(frame_count * 0.03) * 20,
            'lane_change': frame_count % 200 == 0
        }
        
        # Process unique features
        unique_results = enhanced_processing(frame, demo_lane_data)
        
        # Create enhanced display
        display_frame = create_enhanced_display(frame, demo_lane_data, unique_results, unique_system)
        
        # Show windows
        cv2.imshow("🚀 UNIQUE FEATURES DEMO 🚀", display_frame)
        
        # Print insights every 100 frames
        if frame_count % 100 == 0:
            print_insights(unique_results, unique_system)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

def create_enhanced_display(frame, lane_data, unique_results, unique_system):
    """Create clean, professional display with organized layout"""
    display = frame.copy()
    img_height, img_width = display.shape[:2]
    
    # Create clean overlay panel
    overlay = display.copy()
    cv2.rectangle(overlay, (10, 10), (400, img_height-10), (0, 0, 0), -1)
    cv2.addWeighted(display, 0.7, overlay, 0.3, 0, display)
    
    # Colors
    primary_color = (0, 255, 255)    # Cyan
    success_color = (0, 255, 0)      # Green
    warning_color = (0, 165, 255)    # Orange
    danger_color = (0, 0, 255)       # Red
    text_color = (255, 255, 255)     # White
    accent_color = (255, 255, 0)     # Yellow
    
    y_pos = 40
    
    # Header
    cv2.putText(display, "🚀 UNIQUE FEATURES DEMO", (20, y_pos), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, primary_color, 2)
    y_pos += 40
    
    # Basic metrics
    cv2.putText(display, "📊 DRIVING METRICS", (20, y_pos), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, accent_color, 2)
    y_pos += 30
    
    cv2.putText(display, f"← Left: {lane_data['left_distance']:.1f}m", 
                (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, success_color, 1)
    y_pos += 20
    
    cv2.putText(display, f"→ Right: {lane_data['right_distance']:.1f}m", 
                (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, success_color, 1)
    y_pos += 20
    
    safety_color = success_color if lane_data['safety_score'] > 80 else warning_color if lane_data['safety_score'] > 60 else danger_color
    cv2.putText(display, f"🛡️ Safety: {lane_data['safety_score']:.0f}/100", 
                (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, safety_color, 1)
    y_pos += 35
    
    # AI Features
    cv2.putText(display, "🤖 AI FEATURES", (20, y_pos), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, accent_color, 2)
    y_pos += 30
    
    # Weather
    if 'weather' in unique_results:
        weather = unique_results['weather']
        weather_icon = "☀️" if weather == "sunny" else "🌧️" if weather == "rainy" else "🌫️" if weather == "foggy" else "🌙" if weather == "night" else "❄️"
        cv2.putText(display, f"{weather_icon} {weather.title()}", 
                    (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)
        y_pos += 20
    
    # Emotion
    if 'emotions' in unique_results and unique_results['emotions']:
        emotion = unique_results['emotions'][0]['emotion']
        emotion_icon = "😊" if emotion == "happy" else "😐" if emotion == "neutral" else "😴" if emotion == "tired" else "😰" if emotion == "stressed" else "🎯"
        emotion_color = success_color if emotion in ["happy", "focused"] else warning_color if emotion == "tired" else text_color
        cv2.putText(display, f"{emotion_icon} {emotion.title()}", 
                    (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, emotion_color, 1)
        y_pos += 20
    
    # Fatigue
    if 'fatigue' in unique_results:
        fatigue = unique_results['fatigue']
        fatigue_level = fatigue.get('fatigue_level', 'unknown')
        fatigue_icon = "😊" if fatigue_level == "low" else "😴" if fatigue_level == "medium" else "😵"
        fatigue_color = success_color if fatigue_level == "low" else warning_color if fatigue_level == "medium" else danger_color
        cv2.putText(display, f"{fatigue_icon} {fatigue_level.title()}", 
                    (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, fatigue_color, 1)
        y_pos += 25
    
    # Gamification
    cv2.putText(display, "🎮 GAMIFICATION", (20, y_pos), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, accent_color, 2)
    y_pos += 30
    
    cv2.putText(display, f"Level {unique_system.gamification.driver_level}", 
                (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, accent_color, 1)
    y_pos += 20
    
    cv2.putText(display, f"{unique_system.gamification.experience_points:.0f} XP", 
                (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, accent_color, 1)
    y_pos += 20
    
    if unique_system.gamification.achievements:
        cv2.putText(display, f"🏆 {len(unique_system.gamification.achievements)} Achievements", 
                    (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 215, 0), 1)
        y_pos += 25
    
    # Community
    cv2.putText(display, "👥 COMMUNITY", (20, y_pos), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, accent_color, 2)
    y_pos += 30
    
    community_stats = unique_system.social_features.driver_community.community_stats
    cv2.putText(display, f"{community_stats['total_drivers']} Drivers", 
                (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)
    y_pos += 20
    
    cv2.putText(display, f"Avg Safety: {community_stats['average_safety_score']:.1f}", 
                (20, y_pos), cv2.FONT_HERSHEY_SIMPLEX, 0.5, text_color, 1)
    
    return display

def get_weather_color(weather):
    """Get color based on weather condition"""
    colors = {
        'sunny': (0, 255, 255),    # Yellow
        'rainy': (255, 0, 0),      # Blue
        'foggy': (128, 128, 128),  # Gray
        'night': (0, 0, 255),      # Red
        'snowy': (255, 255, 255)   # White
    }
    return colors.get(weather, (255, 255, 255))

def get_emotion_color(emotion):
    """Get color based on emotion"""
    colors = {
        'happy': (0, 255, 0),      # Green
        'neutral': (255, 255, 255), # White
        'focused': (0, 255, 255),  # Yellow
        'tired': (0, 0, 255),      # Red
        'stressed': (255, 0, 255)   # Magenta
    }
    return colors.get(emotion, (255, 255, 255))

def print_insights(unique_results, unique_system):
    """Print detailed insights"""
    print("\n" + "="*60)
    print("🚀 UNIQUE FEATURES INSIGHTS 🚀")
    print("="*60)
    
    # Weather insights
    if 'weather' in unique_results:
        print(f"🌤️ Current Weather: {unique_results['weather'].title()}")
        if 'weather_tips' in unique_results:
            print("💡 Weather Tips:")
            for tip in unique_results['weather_tips']:
                print(f"   {tip}")
    
    # Emotion insights
    if 'emotions' in unique_results and unique_results['emotions']:
        emotion = unique_results['emotions'][0]
        print(f"😊 Driver Emotion: {emotion['emotion'].title()} (Confidence: {emotion['confidence']:.2f})")
    
    # Fatigue insights
    if 'fatigue' in unique_results:
        fatigue = unique_results['fatigue']
        print(f"😴 Fatigue Level: {fatigue.get('fatigue_level', 'unknown').title()}")
        print(f"💭 Recommendation: {fatigue.get('recommendation', 'N/A')}")
    
    # Gamification insights
    print(f"🎮 Driver Level: {unique_system.gamification.driver_level}")
    print(f"⭐ Experience Points: {unique_system.gamification.experience_points}")
    print(f"🏆 Achievements Unlocked: {len(unique_system.gamification.achievements)}")
    
    # Coaching insights
    if 'coaching' in unique_results and unique_results['coaching']:
        print("💡 Coaching Tips:")
        for tip in unique_results['coaching']:
            print(f"   {tip['message']}")
    
    # AI insights
    if 'insights' in unique_results and unique_results['insights']:
        print("🧠 AI Insights:")
        for insight in unique_results['insights']:
            print(f"   {insight['message']}")
    
    print("="*60)

def showcase_all_features():
    """Showcase all unique features"""
    print("🚀 STARTING UNIQUE FEATURES SHOWCASE 🚀")
    print("This demo will show:")
    print("✅ AI-Powered Driver Coaching")
    print("✅ Emotion & Fatigue Detection")
    print("✅ Weather-Adaptive Detection")
    print("✅ Gamification System")
    print("✅ Social Driving Features")
    print("✅ Predictive Maintenance")
    print("✅ AI Insights Engine")
    print("✅ Pattern Recognition")
    print("\nPress 'q' to quit the demo")
    print("="*60)
    
    create_demo_video()

if __name__ == "__main__":
    showcase_all_features()
