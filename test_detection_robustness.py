import numpy as np
import cv2
import detection


def make_color_image(center=(100, 80), size=(200, 200), radius=12, color=(0, 255, 0)):
    img = np.zeros((size[1], size[0], 3), dtype=np.uint8)
    cv2.circle(img, center, radius, color, -1)
    return img


def add_noise(img, sigma=20):
    noise = np.random.normal(0, sigma, img.shape).astype(np.float32)
    dst = img.astype(np.float32) + noise
    dst = np.clip(dst, 0, 255).astype(np.uint8)
    return dst


def test_no_target_returns_none():
    img = np.zeros((200, 200, 3), dtype=np.uint8)
    # a narrow HSV range that won't match anything in a black image
    lower = np.array([40, 100, 80])
    upper = np.array([85, 255, 255])
    target, mask = detection.find_color_target(img, lower, upper)
    assert target is None


def test_small_blob_ignored():
    img = make_color_image(radius=2)
    sample_bgr = np.uint8([[[0, 255, 0]]])
    hsv = cv2.cvtColor(sample_bgr, cv2.COLOR_BGR2HSV)[0][0]
    lower = np.clip(hsv - np.array([10, 40, 40]), 0, [179, 255, 255])
    upper = np.clip(hsv + np.array([10, 40, 40]), 0, [179, 255, 255])
    target, mask = detection.find_color_target(img, lower, upper)
    assert target is None


def test_detection_with_noise():
    img = make_color_image()
    noisy = add_noise(img, sigma=18)
    sample_bgr = np.uint8([[[0, 255, 0]]])
    hsv = cv2.cvtColor(sample_bgr, cv2.COLOR_BGR2HSV)[0][0]
    lower = np.clip(hsv - np.array([10, 40, 40]), 0, [179, 255, 255])
    upper = np.clip(hsv + np.array([10, 40, 40]), 0, [179, 255, 255])
    target, mask = detection.find_color_target(noisy, lower, upper)
    assert target is not None
    tx, ty = target
    assert abs(tx - 100) <= 6
    assert abs(ty - 80) <= 6


def test_template_detection_fails_for_nonmatching():
    template = make_color_image(center=(32, 32), size=(64, 64), radius=10)
    gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
    big = np.zeros((200, 200, 3), dtype=np.uint8)
    gray_big = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY)
    center, rect = detection.find_template_target(gray_big, gray_template, threshold=0.7)
    assert center is None
