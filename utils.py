import numpy as np
import cv2
import pickle
import os

# Globals to store lane fits
left_a, left_b, left_c = [], [], []
right_a, right_b, right_c = [], [], []

def nothing(x):
    pass

def undistort(img, cal_dir=None):
    if cal_dir is None:
        cal_dir = os.path.join(os.path.dirname(__file__), "cal_pickle.p")
    if not os.path.exists(cal_dir):
        raise FileNotFoundError(f"Calibration file not found: {cal_dir}")
    with open(cal_dir,'rb') as f:
        file = pickle.load(f)
    mtx = file['mtx']
    dist = file['dist']
    return cv2.undistort(img, mtx, dist, None, mtx)

def colorFilter(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lowerYellow = np.array([18,94,140])
    upperYellow = np.array([48,255,255])
    lowerWhite = np.array([0,0,200])
    upperWhite = np.array([255,255,255])
    mask = cv2.inRange(hsv, lowerWhite, upperWhite) | cv2.inRange(hsv, lowerYellow, upperYellow)
    return mask

def thresholding(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray,(5,5),0)
    canny = cv2.Canny(blur,50,100)
    color = colorFilter(img)
    combined = cv2.bitwise_or(canny,color)
    return combined, canny, color

def initializeTrackbars(initialVals):
    cv2.namedWindow("Trackbars")
    cv2.resizeWindow("Trackbars",360,240)
    cv2.createTrackbar("Width Top","Trackbars",initialVals[0],50,nothing)
    cv2.createTrackbar("Height Top","Trackbars",initialVals[1],100,nothing)
    cv2.createTrackbar("Width Bottom","Trackbars",initialVals[2],50,nothing)
    cv2.createTrackbar("Height Bottom","Trackbars",initialVals[3],100,nothing)

def valTrackbars():
    try:
        wT = cv2.getTrackbarPos("Width Top","Trackbars")
        hT = cv2.getTrackbarPos("Height Top","Trackbars")
        wB = cv2.getTrackbarPos("Width Bottom","Trackbars")
        hB = cv2.getTrackbarPos("Height Bottom","Trackbars")
    except:
        # Default values if trackbars are not available
        wT, hT, wB, hB = 24, 55, 12, 100
    
    src = np.float32([
        (wT/100,hT/100),
        (1-wT/100,hT/100),
        (wB/100,hB/100),
        (1-wB/100,hB/100)
    ])
    return src

def drawPoints(img, src):
    img_size = np.array([img.shape[1], img.shape[0]])
    src_pts = src*img_size
    for pt in src_pts:
        cv2.circle(img,(int(pt[0]),int(pt[1])),15,(0,0,255),cv2.FILLED)
    return img

def perspective_warp(img,dst_size=(1280,720),
                     src=np.float32([(0.43,0.65),(0.58,0.65),(0.1,1),(1,1)]),
                     dst=np.float32([(0,0),(1,0),(0,1),(1,1)])):
    img_size = np.array([img.shape[1], img.shape[0]])
    src = (src * img_size).astype(np.float32)
    dst = (dst * np.array(dst_size)).astype(np.float32)
    M = cv2.getPerspectiveTransform(src,dst)
    return cv2.warpPerspective(img,M,dst_size)

def inv_perspective_warp(img,dst_size=(1280,720),
                         src=np.float32([(0,0),(1,0),(0,1),(1,1)]),
                         dst=np.float32([(0.43,0.65),(0.58,0.65),(0.1,1),(1,1)])):
    img_size = np.array([img.shape[1], img.shape[0]])
    src = (src * img_size).astype(np.float32)
    dst = (dst * np.array(dst_size)).astype(np.float32)
    M = cv2.getPerspectiveTransform(src,dst)
    return cv2.warpPerspective(img,M,dst_size)

def get_hist(img):
    return np.sum(img[img.shape[0]//2:,:],axis=0)

# ---------------- Lane detection ----------------
def sliding_window(img, nwindows=15, margin=50, minpix=1, draw_windows=True):
    global left_a, left_b, left_c, right_a, right_b, right_c
    left_fit_ = np.zeros(3)
    right_fit_ = np.zeros(3)
    out_img = np.dstack((img,img,img))*255
    histogram = get_hist(img)
    midpoint = int(histogram.shape[0]/2)
    leftx_base = np.argmax(histogram[:midpoint])
    rightx_base = np.argmax(histogram[midpoint:])+midpoint
    window_height = int(img.shape[0]/nwindows)
    nonzero = img.nonzero()
    nonzeroy = np.array(nonzero[0])
    nonzerox = np.array(nonzero[1])
    leftx_current = leftx_base
    rightx_current = rightx_base
    left_lane_inds = []
    right_lane_inds = []

    for window in range(nwindows):
        win_y_low = img.shape[0]-(window+1)*window_height
        win_y_high = img.shape[0]-window*window_height
        win_xleft_low = leftx_current - margin
        win_xleft_high = leftx_current + margin
        win_xright_low = rightx_current - margin
        win_xright_high = rightx_current + margin
        if draw_windows:
            cv2.rectangle(out_img,(win_xleft_low,win_y_low),(win_xleft_high,win_y_high),(100,255,255),1)
            cv2.rectangle(out_img,(win_xright_low,win_y_low),(win_xright_high,win_y_high),(100,255,255),1)
        good_left_inds = ((nonzeroy>=win_y_low)&(nonzeroy<win_y_high)&(nonzerox>=win_xleft_low)&(nonzerox<win_xleft_high)).nonzero()[0]
        good_right_inds = ((nonzeroy>=win_y_low)&(nonzeroy<win_y_high)&(nonzerox>=win_xright_low)&(nonzerox<win_xright_high)).nonzero()[0]
        left_lane_inds.append(good_left_inds)
        right_lane_inds.append(good_right_inds)
        if len(good_left_inds)>minpix:
            leftx_current = int(np.mean(nonzerox[good_left_inds]))
        if len(good_right_inds)>minpix:
            rightx_current = int(np.mean(nonzerox[good_right_inds]))

    left_lane_inds = np.concatenate(left_lane_inds)
    right_lane_inds = np.concatenate(right_lane_inds)
    leftx = nonzerox[left_lane_inds]
    lefty = nonzeroy[left_lane_inds]
    rightx = nonzerox[right_lane_inds]
    righty = nonzeroy[right_lane_inds]

    if leftx.size==0 or rightx.size==0:
        return img,(0,0),(0,0),0

    left_fit = np.polyfit(lefty,leftx,2)
    right_fit = np.polyfit(righty,rightx,2)
    left_a.append(left_fit[0]); left_b.append(left_fit[1]); left_c.append(left_fit[2])
    right_a.append(right_fit[0]); right_b.append(right_fit[1]); right_c.append(right_fit[2])

    left_fit_[0] = np.mean(left_a[-10:])
    left_fit_[1] = np.mean(left_b[-10:])
    left_fit_[2] = np.mean(left_c[-10:])
    right_fit_[0] = np.mean(right_a[-10:])
    right_fit_[1] = np.mean(right_b[-10:])
    right_fit_[2] = np.mean(right_c[-10:])
    ploty = np.linspace(0,img.shape[0]-1,img.shape[0])
    left_fitx = left_fit_[0]*ploty**2 + left_fit_[1]*ploty + left_fit_[2]
    right_fitx = right_fit_[0]*ploty**2 + right_fit_[1]*ploty + right_fit_[2]

    out_img[nonzeroy[left_lane_inds],nonzerox[left_lane_inds]] = [255,0,100]
    out_img[nonzeroy[right_lane_inds],nonzerox[right_lane_inds]] = [0,100,255]
    return out_img,(left_fitx,right_fitx),(left_fit_,right_fit_),ploty

def get_curve(img,leftx,rightx):
    ploty = np.linspace(0,img.shape[0]-1,img.shape[0])
    y_eval = np.max(ploty)
    ym_per_pix = 1/img.shape[0]
    xm_per_pix = 0.1/img.shape[0]
    left_fit_cr = np.polyfit(ploty*ym_per_pix, leftx*xm_per_pix,2)
    right_fit_cr = np.polyfit(ploty*ym_per_pix, rightx*xm_per_pix,2)
    left_curverad = ((1+(2*left_fit_cr[0]*y_eval*ym_per_pix + left_fit_cr[1])**2)**1.5)/abs(2*left_fit_cr[0])
    right_curverad = ((1+(2*right_fit_cr[0]*y_eval*ym_per_pix + right_fit_cr[1])**2)**1.5)/abs(2*right_fit_cr[0])
    return left_curverad, right_curverad

def calculate_lane_distances(img, left_fit, right_fit):
    """Calculate exact distances to lane boundaries"""
    img_height, img_width = img.shape[:2]
    
    # Get lane positions at bottom of image (closest to vehicle)
    y_bottom = img_height - 1
    left_lane_x = left_fit[0] * y_bottom**2 + left_fit[1] * y_bottom + left_fit[2]
    right_lane_x = right_fit[0] * y_bottom**2 + right_fit[1] * y_bottom + right_fit[2]
    
    # Vehicle position (center of image)
    vehicle_x = img_width // 2
    
    # Convert pixels to meters (approximate conversion)
    pixels_per_meter = 30  # This should be calibrated based on camera setup
    
    # Calculate distances
    distance_to_left_lane = abs(vehicle_x - left_lane_x) / pixels_per_meter
    distance_to_right_lane = abs(right_lane_x - vehicle_x) / pixels_per_meter
    
    # Calculate lane width
    lane_width = abs(right_lane_x - left_lane_x) / pixels_per_meter
    
    # Calculate vehicle offset from lane center
    lane_center = (left_lane_x + right_lane_x) / 2
    vehicle_offset = abs(vehicle_x - lane_center) / pixels_per_meter
    
    return distance_to_left_lane, distance_to_right_lane, lane_width, vehicle_offset

def draw_lanes(img,left_fit,right_fit,frameWidth,frameHeight,src):
    ploty = np.linspace(0,img.shape[0]-1,img.shape[0])
    color_img = np.zeros_like(img)
    left = np.array([np.transpose(np.vstack([left_fit,ploty]))])
    right = np.array([np.flipud(np.transpose(np.vstack([right_fit,ploty])))]).astype(np.int32)
    left = left.astype(np.int32)
    points = np.hstack((left,right))
    cv2.fillPoly(color_img, points, (0,200,255))
    inv = inv_perspective_warp(color_img,(frameWidth,frameHeight),dst=src)
    return cv2.addWeighted(img,0.5,inv,0.7,0)

def drawLines(img,curve):
    """Clean, professional UI with organized layout"""
    img_height, img_width = img.shape[:2]
    
    # Create semi-transparent overlay for better text readability
    overlay = img.copy()
    cv2.rectangle(overlay, (10, 10), (350, img_height-10), (0, 0, 0), -1)
    cv2.addWeighted(img, 0.7, overlay, 0.3, 0, img)
    
    # Try to get actual lane distances from global variable
    try:
        import sys
        main_module = sys.modules['__main__']
        if hasattr(main_module, 'lane_distances'):
            distances = main_module.lane_distances
            distance_to_left = distances['left']
            distance_to_right = distances['right']
            lane_width = distances['width']
            vehicle_offset = distances['offset']
            safety_score = distances.get('safety_score', 100)
        else:
            distance_to_left = 1.5
            distance_to_right = 1.5
            lane_width = 3.0
            vehicle_offset = 0.0
            safety_score = 100
    except:
        distance_to_left = 1.5
        distance_to_right = 1.5
        lane_width = 3.0
        vehicle_offset = 0.0
        safety_score = 100
    
    # Colors
    primary_color = (0, 255, 255)    # Cyan
    success_color = (0, 255, 0)      # Green
    warning_color = (0, 165, 255)    # Orange
    danger_color = (0, 0, 255)       # Red
    text_color = (255, 255, 255)     # White
    accent_color = (255, 255, 0)      # Yellow
    
    # Font settings
    font_large = cv2.FONT_HERSHEY_SIMPLEX
    font_medium = cv2.FONT_HERSHEY_SIMPLEX
    font_small = cv2.FONT_HERSHEY_SIMPLEX
    
    y_pos = 40
    
    # Header
    cv2.putText(img, "LANE DETECTION SYSTEM", (20, y_pos), font_large, 0.8, primary_color, 2)
    y_pos += 40
    
    # Curve information with icon
    direction = 'Right' if curve > 10 else 'Left' if curve < -10 else 'Straight'
    curve_color = success_color if abs(curve) < 20 else warning_color if abs(curve) < 50 else danger_color
    cv2.putText(img, f"↻ Curve: {int(curve)} {direction}", (20, y_pos), font_medium, 0.6, curve_color, 2)
    y_pos += 35
    
    # Distance metrics in organized layout
    cv2.putText(img, "DISTANCE METRICS", (20, y_pos), font_medium, 0.5, accent_color, 1)
    y_pos += 25
    
    # Left distance
    left_color = success_color if distance_to_left > 1.5 else warning_color if distance_to_left > 1.0 else danger_color
    cv2.putText(img, f"← Left: {distance_to_left:.1f}m", (20, y_pos), font_small, 0.5, left_color, 1)
    y_pos += 20
    
    # Right distance
    right_color = success_color if distance_to_right > 1.5 else warning_color if distance_to_right > 1.0 else danger_color
    cv2.putText(img, f"→ Right: {distance_to_right:.1f}m", (20, y_pos), font_small, 0.5, right_color, 1)
    y_pos += 20
    
    # Lane width
    cv2.putText(img, f"↔ Width: {lane_width:.1f}m", (20, y_pos), font_small, 0.5, text_color, 1)
    y_pos += 20
    
    # Vehicle offset
    offset_color = success_color if vehicle_offset < 0.3 else warning_color if vehicle_offset < 0.5 else danger_color
    cv2.putText(img, f"↑ Offset: {vehicle_offset:.1f}m", (20, y_pos), font_small, 0.5, offset_color, 1)
    y_pos += 35
    
    # Safety score with visual indicator
    safety_color = success_color if safety_score > 80 else warning_color if safety_score > 60 else danger_color
    cv2.putText(img, f"🛡️ Safety: {safety_score}/100", (20, y_pos), font_medium, 0.6, safety_color, 2)
    y_pos += 35
    
    # Status indicators
    cv2.putText(img, "STATUS", (20, y_pos), font_medium, 0.5, accent_color, 1)
    y_pos += 25
    
    # Lane change detection
    try:
        import sys
        main_module = sys.modules['__main__']
        if hasattr(main_module, 'lane_distances') and main_module.lane_distances.get('lane_change', False):
            cv2.putText(img, "⚠️ Lane Change Detected", (20, y_pos), font_small, 0.5, warning_color, 1)
            y_pos += 20
    except:
        pass
    
    # Weather and driver state (if available)
    try:
        if 'unique_features_data' in globals() and unique_features_data:
            if 'weather' in unique_features_data:
                weather = unique_features_data['weather']
                weather_icon = "☀️" if weather == "sunny" else "🌧️" if weather == "rainy" else "🌫️" if weather == "foggy" else "🌙" if weather == "night" else "❄️"
                cv2.putText(img, f"{weather_icon} {weather.title()}", (20, y_pos), font_small, 0.5, text_color, 1)
                y_pos += 20
            
            if 'fatigue' in unique_features_data:
                fatigue = unique_features_data['fatigue']
                fatigue_level = fatigue.get('fatigue_level', 'unknown')
                fatigue_icon = "😊" if fatigue_level == "low" else "😴" if fatigue_level == "medium" else "😵"
                fatigue_color = success_color if fatigue_level == "low" else warning_color if fatigue_level == "medium" else danger_color
                cv2.putText(img, f"{fatigue_icon} Driver: {fatigue_level.title()}", (20, y_pos), font_small, 0.5, fatigue_color, 1)
                y_pos += 20
    except:
        pass
    
    # Gamification (if available)
    try:
        if 'unique_system' in globals():
            cv2.putText(img, f"🎮 Level {unique_system.gamification.driver_level}", (20, y_pos), font_small, 0.5, accent_color, 1)
            y_pos += 20
            cv2.putText(img, f"⭐ {unique_system.gamification.experience_points} XP", (20, y_pos), font_small, 0.5, accent_color, 1)
            y_pos += 25
    except:
        pass
    
    # Critical alerts (only show if there's an actual issue)
    alert_y = img_height - 80
    
    # Lane proximity alerts
    if distance_to_left < 0.5 or distance_to_right < 0.5:
        cv2.putText(img, "🚨 CRITICAL: Too close to lane edge!", (20, alert_y), font_medium, 0.6, danger_color, 2)
        alert_y += 25
        cv2.putText(img, "Steer towards center immediately", (20, alert_y), font_small, 0.5, danger_color, 1)
    elif distance_to_left < 1.0 or distance_to_right < 1.0:
        cv2.putText(img, "⚠️ WARNING: Close to lane edge", (20, alert_y), font_medium, 0.6, warning_color, 2)
        alert_y += 25
        cv2.putText(img, "Adjust position for safety", (20, alert_y), font_small, 0.5, warning_color, 1)
    
    # Curve alerts
    if abs(curve) > 100:
        cv2.putText(img, "🚨 DANGER: Very sharp curve!", (20, alert_y), font_medium, 0.6, danger_color, 2)
        alert_y += 25
        cv2.putText(img, "Reduce speed significantly", (20, alert_y), font_small, 0.5, danger_color, 1)
    elif abs(curve) > 50:
        cv2.putText(img, "⚠️ Sharp curve ahead", (20, alert_y), font_medium, 0.6, warning_color, 2)
        alert_y += 25
        cv2.putText(img, "Reduce speed and stay alert", (20, alert_y), font_small, 0.5, warning_color, 1)
    
    return img

def stackImages(scale,imgArray):
    rows = len(imgArray)
    cols = len(imgArray[0])
    rowImgs=[]
    for row in imgArray:
        imgs=[]
        for img in row:
            if len(img.shape)==2: img=cv2.cvtColor(img,cv2.COLOR_GRAY2BGR)
            img=cv2.resize(img,(0,0),fx=scale,fy=scale)
            imgs.append(img)
        rowImgs.append(np.hstack(imgs))
    return np.vstack(rowImgs)
