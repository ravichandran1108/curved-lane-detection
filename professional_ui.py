"""
🎨 Professional UI Design for Lane Detection System
Clean, modern, and organized user interface
"""

import cv2
import numpy as np

class ProfessionalUI:
    def __init__(self):
        # Professional color scheme
        self.colors = {
            'primary': (0, 150, 255),      # Blue
            'secondary': (0, 200, 100),     # Green
            'accent': (255, 200, 0),        # Gold
            'warning': (0, 100, 255),       # Orange
            'danger': (0, 50, 255),         # Red
            'success': (0, 255, 100),       # Bright Green
            'text': (255, 255, 255),        # White
            'text_secondary': (200, 200, 200), # Light Gray
            'background': (20, 20, 20),     # Dark Gray
            'panel': (40, 40, 40)           # Panel Gray
        }
        
        # Typography
        self.fonts = {
            'title': cv2.FONT_HERSHEY_SIMPLEX,
            'heading': cv2.FONT_HERSHEY_SIMPLEX,
            'body': cv2.FONT_HERSHEY_SIMPLEX,
            'small': cv2.FONT_HERSHEY_SIMPLEX
        }
        
        self.sizes = {
            'title': 0.8,
            'heading': 0.6,
            'body': 0.5,
            'small': 0.4
        }
        
        self.thickness = {
            'title': 2,
            'heading': 2,
            'body': 1,
            'small': 1
        }
    
    def create_info_panel(self, img, lane_data, unique_data=None):
        """Create a professional information panel"""
        img_height, img_width = img.shape[:2]
        
        # Panel dimensions
        panel_width = 320
        panel_height = img_height - 20
        panel_x = img_width - panel_width - 10
        panel_y = 10
        
        # Create semi-transparent background
        overlay = img.copy()
        cv2.rectangle(overlay, (panel_x, panel_y), (panel_x + panel_width, panel_y + panel_height), 
                     self.colors['background'], -1)
        cv2.addWeighted(img, 0.8, overlay, 0.2, 0, img)
        
        # Add subtle border
        cv2.rectangle(img, (panel_x, panel_y), (panel_x + panel_width, panel_y + panel_height), 
                     self.colors['primary'], 2)
        
        # Content positioning
        x_pos = panel_x + 15
        y_pos = panel_y + 30
        
        # Title
        cv2.putText(img, "LANE DETECTION SYSTEM", (x_pos, y_pos), 
                   self.fonts['title'], self.sizes['title'], self.colors['primary'], self.thickness['title'])
        y_pos += 40
        
        # Status indicator
        status_color = self.colors['success'] if lane_data.get('safety_score', 100) > 80 else \
                      self.colors['warning'] if lane_data.get('safety_score', 100) > 60 else \
                      self.colors['danger']
        
        cv2.putText(img, "● SYSTEM ACTIVE", (x_pos, y_pos), 
                   self.fonts['heading'], self.sizes['heading'], status_color, self.thickness['heading'])
        y_pos += 35
        
        # Separator line
        cv2.line(img, (x_pos, y_pos), (x_pos + panel_width - 30, y_pos), self.colors['primary'], 1)
        y_pos += 20
        
        # Distance Metrics Section
        self._draw_section_header(img, x_pos, y_pos, "DISTANCE METRICS")
        y_pos += 25
        
        # Left distance
        left_dist = lane_data.get('left_distance', 0)
        left_color = self.colors['success'] if left_dist > 1.5 else \
                    self.colors['warning'] if left_dist > 1.0 else \
                    self.colors['danger']
        cv2.putText(img, f"Left Lane: {left_dist:.1f}m", (x_pos, y_pos), 
                   self.fonts['body'], self.sizes['body'], left_color, self.thickness['body'])
        y_pos += 20
        
        # Right distance
        right_dist = lane_data.get('right_distance', 0)
        right_color = self.colors['success'] if right_dist > 1.5 else \
                     self.colors['warning'] if right_dist > 1.0 else \
                     self.colors['danger']
        cv2.putText(img, f"Right Lane: {right_dist:.1f}m", (x_pos, y_pos), 
                   self.fonts['body'], self.sizes['body'], right_color, self.thickness['body'])
        y_pos += 20
        
        # Lane width
        lane_width = lane_data.get('lane_width', 0)
        cv2.putText(img, f"Lane Width: {lane_width:.1f}m", (x_pos, y_pos), 
                   self.fonts['body'], self.sizes['body'], self.colors['text'], self.thickness['body'])
        y_pos += 20
        
        # Vehicle offset
        offset = lane_data.get('offset', 0)
        offset_color = self.colors['success'] if offset < 0.3 else \
                      self.colors['warning'] if offset < 0.5 else \
                      self.colors['danger']
        cv2.putText(img, f"Center Offset: {offset:.1f}m", (x_pos, y_pos), 
                   self.fonts['body'], self.sizes['body'], offset_color, self.thickness['body'])
        y_pos += 35
        
        # Safety Score Section
        self._draw_section_header(img, x_pos, y_pos, "SAFETY ANALYSIS")
        y_pos += 25
        
        safety_score = lane_data.get('safety_score', 100)
        safety_color = self.colors['success'] if safety_score > 80 else \
                      self.colors['warning'] if safety_score > 60 else \
                      self.colors['danger']
        
        # Safety score with progress bar
        cv2.putText(img, f"Safety Score: {safety_score}/100", (x_pos, y_pos), 
                   self.fonts['heading'], self.sizes['heading'], safety_color, self.thickness['heading'])
        y_pos += 25
        
        # Progress bar
        bar_width = 200
        bar_height = 8
        bar_x = x_pos
        bar_y = y_pos
        
        # Background bar
        cv2.rectangle(img, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), 
                     self.colors['panel'], -1)
        
        # Progress fill
        progress_width = int((safety_score / 100) * bar_width)
        cv2.rectangle(img, (bar_x, bar_y), (bar_x + progress_width, bar_y + bar_height), 
                     safety_color, -1)
        
        y_pos += 25
        
        # Curve information
        curve = lane_data.get('curve_radius', 0)
        direction = 'Right' if curve > 10 else 'Left' if curve < -10 else 'Straight'
        curve_color = self.colors['success'] if abs(curve) < 20 else \
                     self.colors['warning'] if abs(curve) < 50 else \
                     self.colors['danger']
        
        cv2.putText(img, f"Curve: {int(curve)} {direction}", (x_pos, y_pos), 
                   self.fonts['body'], self.sizes['body'], curve_color, self.thickness['body'])
        y_pos += 35
        
        # Advanced Features Section (if available)
        if unique_data:
            self._draw_section_header(img, x_pos, y_pos, "AI FEATURES")
            y_pos += 25
            
            # Weather
            if 'weather' in unique_data:
                weather = unique_data['weather']
                weather_icon = self._get_weather_icon(weather)
                cv2.putText(img, f"{weather_icon} {weather.title()}", (x_pos, y_pos), 
                           self.fonts['body'], self.sizes['body'], self.colors['text'], self.thickness['body'])
                y_pos += 20
            
            # Driver state
            if 'fatigue' in unique_data:
                fatigue = unique_data['fatigue']
                fatigue_level = fatigue.get('fatigue_level', 'unknown')
                fatigue_icon = self._get_fatigue_icon(fatigue_level)
                fatigue_color = self.colors['success'] if fatigue_level == 'low' else \
                               self.colors['warning'] if fatigue_level == 'medium' else \
                               self.colors['danger']
                cv2.putText(img, f"{fatigue_icon} {fatigue_level.title()}", (x_pos, y_pos), 
                           self.fonts['body'], self.sizes['body'], fatigue_color, self.thickness['body'])
                y_pos += 20
            
            # Gamification
            if 'gamification' in unique_data:
                gamification = unique_data['gamification']
                cv2.putText(img, f"Level {gamification.get('level', 1)}", (x_pos, y_pos), 
                           self.fonts['body'], self.sizes['body'], self.colors['accent'], self.thickness['body'])
                y_pos += 20
                cv2.putText(img, f"{gamification.get('xp', 0):.0f} XP", (x_pos, y_pos), 
                           self.fonts['small'], self.sizes['small'], self.colors['accent'], self.thickness['small'])
                y_pos += 25
        
        # Alerts Section (only show critical alerts)
        critical_alerts = self._get_critical_alerts(lane_data)
        if critical_alerts:
            self._draw_section_header(img, x_pos, y_pos, "ALERTS")
            y_pos += 25
            
            for alert in critical_alerts:
                cv2.putText(img, alert['message'], (x_pos, y_pos), 
                           self.fonts['body'], self.sizes['body'], alert['color'], self.thickness['body'])
                y_pos += 20
        
        return img
    
    def _draw_section_header(self, img, x, y, text):
        """Draw a section header with underline"""
        cv2.putText(img, text, (x, y), 
                   self.fonts['heading'], self.sizes['heading'], self.colors['accent'], self.thickness['heading'])
        cv2.line(img, (x, y + 5), (x + len(text) * 12, y + 5), self.colors['accent'], 1)
    
    def _get_weather_icon(self, weather):
        """Get weather icon"""
        icons = {
            'sunny': '☀️',
            'rainy': '🌧️',
            'foggy': '🌫️',
            'night': '🌙',
            'snowy': '❄️'
        }
        return icons.get(weather, '🌤️')
    
    def _get_fatigue_icon(self, fatigue_level):
        """Get fatigue icon"""
        icons = {
            'low': '😊',
            'medium': '😴',
            'high': '😵'
        }
        return icons.get(fatigue_level, '😐')
    
    def _get_critical_alerts(self, lane_data):
        """Get critical alerts that need immediate attention"""
        alerts = []
        
        left_dist = lane_data.get('left_distance', 0)
        right_dist = lane_data.get('right_distance', 0)
        curve = lane_data.get('curve_radius', 0)
        
        if left_dist < 0.5 or right_dist < 0.5:
            alerts.append({
                'message': 'CRITICAL: Too close to lane edge!',
                'color': self.colors['danger']
            })
        elif left_dist < 1.0 or right_dist < 1.0:
            alerts.append({
                'message': 'WARNING: Close to lane edge',
                'color': self.colors['warning']
            })
        
        if abs(curve) > 100:
            alerts.append({
                'message': 'DANGER: Very sharp curve!',
                'color': self.colors['danger']
            })
        elif abs(curve) > 50:
            alerts.append({
                'message': 'Sharp curve ahead',
                'color': self.colors['warning']
            })
        
        return alerts
    
    def create_minimal_overlay(self, img, lane_data):
        """Create a minimal overlay for the main video"""
        img_height, img_width = img.shape[:2]
        
        # Small corner info box
        box_width = 200
        box_height = 80
        box_x = 10
        box_y = 10
        
        # Semi-transparent background
        overlay = img.copy()
        cv2.rectangle(overlay, (box_x, box_y), (box_x + box_width, box_y + box_height), 
                     self.colors['background'], -1)
        cv2.addWeighted(img, 0.8, overlay, 0.2, 0, img)
        
        # Border
        cv2.rectangle(img, (box_x, box_y), (box_x + box_width, box_y + box_height), 
                     self.colors['primary'], 1)
        
        # Content
        x_pos = box_x + 10
        y_pos = box_y + 25
        
        # Safety score
        safety_score = lane_data.get('safety_score', 100)
        safety_color = self.colors['success'] if safety_score > 80 else \
                      self.colors['warning'] if safety_score > 60 else \
                      self.colors['danger']
        
        cv2.putText(img, f"Safety: {safety_score}/100", (x_pos, y_pos), 
                   self.fonts['body'], self.sizes['body'], safety_color, self.thickness['body'])
        y_pos += 20
        
        # Lane status
        left_dist = lane_data.get('left_distance', 0)
        right_dist = lane_data.get('right_distance', 0)
        
        if left_dist < 1.0 or right_dist < 1.0:
            cv2.putText(img, "⚠️ Lane Warning", (x_pos, y_pos), 
                       self.fonts['small'], self.sizes['small'], self.colors['warning'], self.thickness['small'])
        else:
            cv2.putText(img, "✅ Lane OK", (x_pos, y_pos), 
                       self.fonts['small'], self.sizes['small'], self.colors['success'], self.thickness['small'])
        
        return img







