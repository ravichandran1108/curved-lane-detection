import cv2
import numpy as np
import utils


def draw_synthetic_scene(frame_width: int, frame_height: int, t: int) -> np.ndarray:
	"""Generate a synthetic road scene with curved lane lines.

	- frame_width, frame_height: output resolution
	- t: time step to animate curvature/shift
	"""
	img = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)

	# Background: sky/ground
	img[: frame_height // 2] = (120, 150, 120)  # sky/grass tone
	img[frame_height // 2 :] = (50, 50, 50)     # road base

	# Perspective road polygon (simple trapezoid)
	road_top = int(frame_height * 0.55)
	left_top = int(frame_width * 0.35)
	right_top = int(frame_width * 0.65)
	pts = np.array([
		[left_top, road_top],
		[right_top, road_top],
		[frame_width - 40, frame_height - 1],
		[40, frame_height - 1],
	], dtype=np.int32)
	cv2.fillPoly(img, [pts], (60, 60, 60))

	# Animated curvature parameters
	curve = np.sin(t * 0.03) * 0.0009  # quadratic coefficient animates left/right
	shift = int(np.sin(t * 0.02) * 35)  # lateral shift

	# Generate lane line polylines in image coordinates (y increasing down)
	ys = np.linspace(road_top, frame_height - 1, 240)
	# Lane center path (parabola): x(y) = a*y^2 + b*y + c
	a = curve
	b = -curve * (road_top + frame_height)  # keeps apex roughly around mid
	c = frame_width // 2 + shift

	# Lane width in pixels near bottom (narrows towards horizon)
	lane_half_width_bottom = 120
	lane_half_width_top = 40
	weights = (ys - road_top) / max(1, (frame_height - road_top))
	half_widths = lane_half_width_top + (lane_half_width_bottom - lane_half_width_top) * weights

	xs_center = a * ys**2 + b * ys + c
	xs_left = (xs_center - half_widths).astype(np.int32)
	xs_right = (xs_center + half_widths).astype(np.int32)
	ys_i = ys.astype(np.int32)

	# Draw lane markings
	for x, y in zip(xs_left, ys_i):
		cv2.circle(img, (int(x), int(y)), 2, (255, 255, 255), -1)
	for x, y in zip(xs_right, ys_i):
		cv2.circle(img, (int(x), int(y)), 2, (255, 255, 255), -1)

	# Center dashed line
	for i in range(0, len(ys_i), 8):
		xc = int(xs_center[i])
		yc = int(ys_i[i])
		cv2.circle(img, (xc, yc), 1, (200, 200, 200), -1)

	return img


def main():
	# Simulation resolution (aligned with existing config defaults)
	frame_width = 640
	frame_height = 480

	# Initialize trackbars with the existing utility so perspective src can be tuned
	# Using the non-camera defaults from PathPrediction
	utils.initializeTrackbars([42, 63, 14, 87])

	t = 0
	while True:
		# 1) Generate synthetic frame
		img = draw_synthetic_scene(frame_width, frame_height, t)

		# 2) Run through (most of) the existing pipeline
		#    Skip undistort because this is a synthetic image
		imgThres, imgCanny, imgColor = utils.thresholding(img)
		src = utils.valTrackbars()
		imgWarp = utils.perspective_warp(imgThres, dst_size=(frame_width, frame_height), src=src)
		imgWarpPoints = utils.drawPoints(img.copy(), src)
		imgSliding, curves, lanes, ploty = utils.sliding_window(imgWarp, draw_windows=True)

		# 3) Compose output view
		imgThres_bgr = cv2.cvtColor(imgThres, cv2.COLOR_GRAY2BGR)
		stack = utils.stackImages(0.7, ([img, imgWarpPoints, imgThres_bgr],
		                               [imgColor, imgCanny, imgWarp],
		                               [imgSliding, imgSliding, img]))

		cv2.imshow("Simulation Pipeline", stack)
		key = cv2.waitKey(1) & 0xFF
		if key == ord('q'):
			break

		t += 1

	cv2.destroyAllWindows()


if __name__ == "__main__":
	main()



