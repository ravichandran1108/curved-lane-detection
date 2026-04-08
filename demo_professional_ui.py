"""
🎨 Professional UI Demo
Showcases the clean, modern interface design
"""

import cv2
import numpy as np
import time
from professional_ui import ProfessionalUI

def create_demo_scenario():
    """Create a demo scenario with realistic data"""
    # Simulate realistic lane detection data
    scenarios = [
        {
            'name': 'Normal Driving',
            'lane_data': {
                'left_distance': 1.8,
                'right_distance': 1.7,
                'lane_width': 3.5,
                'offset': 0.2,
                'safety_score': 92,
                'curve_radius': 15
            },
            'unique_data': {
                'weather': 'sunny',
                'fatigue': {'fatigue_level': 'low'},
                'gamification': {'level': 5, 'xp': 1250}
            }
        },
        {
            'name': 'Curve Warning',
            'lane_data': {
                'left_distance': 1.2,
                'right_distance': 1.1,
                'lane_width': 2.3,
                'offset': 0.1,
                'safety_score': 75,
                'curve_radius': 65
            },
            'unique_data': {
                'weather': 'rainy',
                'fatigue': {'fatigue_level': 'medium'},
                'gamification': {'level': 3, 'xp': 850}
            }
        },
        {
            'name': 'Critical Alert',
            'lane_data': {
                'left_distance': 0.4,
                'right_distance': 1.9,
                'lane_width': 2.3,
                'offset': 0.8,
                'safety_score': 45,
                'curve_radius': 120
            },
            'unique_data': {
                'weather': 'foggy',
                'fatigue': {'fatigue_level': 'high'},
                'gamification': {'level': 2, 'xp': 450}
            }
        }
    ]
    return scenarios

def run_professional_ui_demo():
    """Run the professional UI demo"""
    print("🎨 Starting Professional UI Demo")
    print("This demo showcases:")
    print("✅ Clean, organized layout")
    print("✅ Professional color scheme")
    print("✅ Clear information hierarchy")
    print("✅ Minimal distraction design")
    print("✅ Modern typography")
    print("\nPress 'q' to quit, 'n' for next scenario")
    print("="*50)
    
    ui = ProfessionalUI()
    scenarios = create_demo_scenario()
    current_scenario = 0
    
    # Create a demo frame (simulated camera feed)
    demo_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Add some visual elements to make it look like a road
    cv2.rectangle(demo_frame, (0, 300), (640, 480), (50, 50, 50), -1)  # Road
    cv2.rectangle(demo_frame, (0, 0), (640, 300), (100, 150, 100), -1)  # Sky/Grass
    
    # Add lane markings
    cv2.line(demo_frame, (200, 300), (200, 480), (255, 255, 255), 3)
    cv2.line(demo_frame, (440, 300), (440, 480), (255, 255, 255), 3)
    
    # Add lane highlight
    cv2.rectangle(demo_frame, (200, 350), (440, 480), (0, 255, 255), -1)
    cv2.addWeighted(demo_frame, 0.7, demo_frame, 0.3, 0, demo_frame)
    
    while True:
        scenario = scenarios[current_scenario]
        
        # Create main view with minimal overlay
        main_view = demo_frame.copy()
        main_view = ui.create_minimal_overlay(main_view, scenario['lane_data'])
        
        # Create detailed info panel
        info_panel = demo_frame.copy()
        info_panel = ui.create_info_panel(info_panel, scenario['lane_data'], scenario['unique_data'])
        
        # Add scenario title
        cv2.putText(main_view, f"Scenario: {scenario['name']}", (10, 450), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Display windows
        cv2.imshow("🚗 Main View - Clean Interface", main_view)
        cv2.imshow("📊 Detailed Information Panel", info_panel)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('q'):
            break
        elif key == ord('n'):
            current_scenario = (current_scenario + 1) % len(scenarios)
            print(f"Switched to scenario: {scenarios[current_scenario]['name']}")
        
        # Auto-cycle through scenarios every 3 seconds
        if int(time.time()) % 3 == 0:
            current_scenario = (current_scenario + 1) % len(scenarios)
    
    cv2.destroyAllWindows()
    print("\n🎨 Professional UI Demo completed!")

def showcase_ui_features():
    """Showcase specific UI features"""
    print("\n🎨 UI Features Showcase:")
    print("="*30)
    print("📱 Clean Layout:")
    print("   • Organized information panels")
    print("   • Minimal distraction design")
    print("   • Professional color scheme")
    print()
    print("🎯 Information Hierarchy:")
    print("   • Critical alerts at bottom")
    print("   • Status indicators prominently displayed")
    print("   • Detailed metrics in organized sections")
    print()
    print("🎨 Visual Design:")
    print("   • Consistent typography")
    print("   • Color-coded status indicators")
    print("   • Progress bars for metrics")
    print("   • Subtle borders and shadows")
    print()
    print("📊 Data Presentation:")
    print("   • Real-time safety scoring")
    print("   • Distance measurements with color coding")
    print("   • Weather and driver state indicators")
    print("   • Gamification elements")
    print("="*30)

if __name__ == "__main__":
    showcase_ui_features()
    run_professional_ui_demo()


