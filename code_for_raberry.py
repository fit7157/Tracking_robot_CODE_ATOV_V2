import cv2
import mediapipe as mp

import serial
import time 

# 1. 아두이노 시리얼 연결 설정
try:
    ser = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
    time.sleep(2)
    print("아두이노 연결 성공!")
except Exception as e:
    print(f"아두이노 연결 실패: {e}")
    exit()

# 2. MediaPipe Pose 초기화
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    model_complexity=1, # 라즈베리파이 4 성능과 정밀도 균형
    min_detection_confidence=0.4,
    min_tracking_confidence=0.5
)
mp_draw = mp.solutions.drawing_utils

# 3. 카메라 설정
cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
# 제어 임계값 설정
STOP_THRESHOLD = 0.45  # 사람이 너무 가까우면 정지하는 기준


print("프레임 이탈 기반 낙상 감지 시스템 시작... 'q'를 누르면 종료됩니다.")

try:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        frame = cv2.resize(frame, (640, 480))
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(img_rgb)

        # 상태 표시를 위한 기본값 설정
        status_text = "Searching..."
        color = (255, 255, 255)

        if results.pose_landmarks:
            # 사람이 프레임 안에 있는 경우: 추적 로직 수행
            mp_draw.draw_landmarks(frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
            lm = results.pose_landmarks.landmark

            # [좌표 추출] 방향 및 거리 제어용 변수
            cx = int((lm[11].x + lm[12].x) * 640 / 2) # 어깨 중심점(x좌표)
            cy = int(lm[11].y + lm[12].y) * 480/2) #어깨 중심점(y좌표)
            error = cx - 320                         # 중앙으로부터의 오차
            shoulder_width = abs(lm[11].x - lm[12].x) # 거리 측정 기준

            # --- 제어 로직 ---
            # 1. 거리 기반 정지 (너무 가까운 경우)
            if shoulder_width > STOP_THRESHOLD:
                ser.write("999\n".encode())
                status_text = "TOO CLOSE - STOPPED"
                color = (0, 165, 255) # 주황색

            # 2. 정상 트래킹 (적정 거리에서 사람을 따라감)
            else:
                ser.write(f"{error}\n".encode())
                status_text = f"Tracking - Error: {error}"
                color = (0, 255, 0) # 초록색

            # 화면 시각화 (중심점 표시)
            cv2.circle(frame, (cx, cy), 10, color, -1)

        else:
            # --- 요구사항 반영: 사람이 프레임에서 사라진 경우 (낙상으로 간주) ---
            # 인식이 끊기는 즉시 정지 신호(999)를 보냅니다.
            ser.write("999\n".encode())
status_text = "FALL DETECTED (Missing) - STOP"
            color = (0, 0, 255) # 빨간색

        # 화면에 현재 상태 텍스트 출력
        cv2.putText(frame, status_text, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.imshow("Atov Tracking System", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'): break

finally:
    # 프로그램 종료 시 안전을 위해 반드시 정지 신호 전송
    if 'ser' in locals() and ser.is_open:
        ser.write("999\n".encode())
        ser.close()
    cap.release()
    cv2.destroyAllWindows()
이 코드에서 위의 코드와 다른 점이 무엇인지 알려줘