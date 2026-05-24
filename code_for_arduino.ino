//비례제어를 이용한 모터 제어

// 핀 설정
const int ENA = 10;
const int IN1 = 9;
const int IN2 = 8;
const int IN3 = 7;
const int IN4 = 6;
const int ENB = 5;

// 로봇 설정 변수
int baseSpeed = 200;  // 기본 이동 속도 (0~255)
float turnSensitivity = 0.2; // 오차에 따른 회전 민감도

void setup() {
  Serial.begin(9600); // 파이썬과 통신 속도 일치
  
  pinMode(ENA, OUTPUT);
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);
  pinMode(ENB, OUTPUT);
  
  stopRobot(); // 시작 시 정지
}

void loop() {
  if (Serial.available() > 0) {
    String input = Serial.readStringUntil('\n');
    int error = input.toInt();

    if (error == 999) {
      // 정지 신호 (낙상, 근접, 제스처 정지)
      stopRobot();
    } else {
      // 추적 신호 (error 값에 따른 주행)
      moveRobot(error);
    }
  }
}

// 로봇 주행 로직
void moveRobot(int error) {
  // P-제어: 오차가 클수록 한쪽 바퀴를 더 느리게 하여 회전
  int leftSpeed = baseSpeed + (error * turnSensitivity);
  int rightSpeed = baseSpeed - (error * turnSensitivity) + 45;

  // 속도 범위 제한 (0~255)
  leftSpeed = constrain(leftSpeed, 0, 255);
  rightSpeed = constrain(rightSpeed, 0, 255);

  // 왼쪽 모터 전진
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  analogWrite(ENA, leftSpeed);

  // 오른쪽 모터 전진
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
  analogWrite(ENB, rightSpeed);
}

// 정지 로직
void stopRobot() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
  analogWrite(ENA, 0);
  analogWrite(ENB, 0);
}=