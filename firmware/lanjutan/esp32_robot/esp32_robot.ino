/* Even Robot ESP32 firmware: 2x L298N, MPU6050-register-compatible IMU,
 * one ultrasonic sensor, and micro-ROS over Wi-Fi. Arduino-ESP32 core 3.x.
 * Motors are open-loop PWM: no encoders and no motor-speed PID.
 */
#include <Arduino.h>
#include <WiFi.h>
#include <Wire.h>
#include <builtin_interfaces/msg/time.h>
#include <math.h>
#include <micro_ros_arduino.h>
#include <rcl/rcl.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>
#include <rmw_microros/rmw_microros.h>
#include <geometry_msgs/msg/twist.h>
#include <sensor_msgs/msg/imu.h>
#include <sensor_msgs/msg/range.h>
#include <rosidl_runtime_c/string_functions.h>
#include "secrets.h"

// Example pin map: verify and edit for the exact ESP32 board.
static constexpr int SDA_PIN = 21, SCL_PIN = 22;
static constexpr int TRIG_PIN = 4, ECHO_PIN = 35; // Echo 5V must be divided to 3.3V.
static constexpr uint32_t PWM_HZ = 20000;
static constexpr uint8_t PWM_BITS = 8;
static constexpr int PWM_MAX = 255, PWM_MIN_START = 55;
static constexpr float MAX_LINEAR = 0.35f, MAX_ANGULAR = 1.2f, TRACK_WIDTH = 0.32f;
static constexpr float FRONT_STOP_M = 0.55f;
static constexpr uint32_t CMD_TIMEOUT_MS = 500, SENSOR_TIMEOUT_MS = 500;
static constexpr uint32_t IMU_PERIOD_MS = 10, RANGE_PERIOD_MS = 100;

struct Motor { int en, in1, in2; bool invert; };
// Two L298N boards; one H-bridge channel per motor. Remove ENA/ENB jumpers.
Motor frontLeft{25, 26, 27, false};
Motor rearLeft{14, 16, 17, false};
Motor frontRight{32, 33, 18, false};
Motor rearRight{19, 23, 13, false};

// Register-compatible MPU6050 at I2C address 0x68.
static constexpr uint8_t MPU_ADDR = 0x68;
static constexpr int CAL_SAMPLES = 400;
float gyroBiasX = 0, gyroBiasY = 0, gyroBiasZ = 0;
float roll = 0, pitch = 0, yaw = 0;
float targetLinear = 0, targetAngular = 0, rangeM = 0;
uint32_t lastCmdMs = 0, lastRangeMs = 0, lastImuMs = 0, lastRangePubMs = 0, prevImuMs = 0;
bool haveRange = false;

rcl_allocator_t allocator;
rclc_support_t support;
rcl_node_t node;
rclc_executor_t executor;
rcl_subscription_t cmdSub;
rcl_publisher_t imuPub, rangePub;
geometry_msgs__msg__Twist cmdMsg;
sensor_msgs__msg__Imu imuMsg;
sensor_msgs__msg__Range rangeMsg;

void stopAll();
void fatalError() { stopAll(); while (true) delay(100); }

bool readRegs(uint8_t reg, uint8_t *buf, size_t n) {
  Wire.beginTransmission(MPU_ADDR);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom((int)MPU_ADDR, (int)n) != n) return false;
  for (size_t i = 0; i < n; ++i) buf[i] = Wire.read();
  return true;
}

void writeReg(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(MPU_ADDR); Wire.write(reg); Wire.write(value);
  if (Wire.endTransmission() != 0) fatalError();
}

int16_t signed16(const uint8_t *b, int i) {
  return (int16_t)(((uint16_t)b[i] << 8) | b[i + 1]);
}

void initMotor(const Motor &m) {
  pinMode(m.in1, OUTPUT); pinMode(m.in2, OUTPUT);
  digitalWrite(m.in1, LOW); digitalWrite(m.in2, LOW);
  if (!ledcAttach(m.en, PWM_HZ, PWM_BITS)) fatalError();
  ledcWrite(m.en, 0);
}

void setMotor(const Motor &m, float value) {
  if (m.invert) value = -value;
  value = constrain(value, -1.0f, 1.0f);
  if (fabsf(value) < 0.001f) {
    digitalWrite(m.in1, LOW); digitalWrite(m.in2, LOW); ledcWrite(m.en, 0); return;
  }
  digitalWrite(m.in1, value > 0 ? HIGH : LOW);
  digitalWrite(m.in2, value > 0 ? LOW : HIGH);
  int duty = PWM_MIN_START + (int)(fabsf(value) * (PWM_MAX - PWM_MIN_START));
  ledcWrite(m.en, constrain(duty, 0, PWM_MAX));
}

void stopAll() {
  setMotor(frontLeft, 0); setMotor(rearLeft, 0);
  setMotor(frontRight, 0); setMotor(rearRight, 0);
}

void cmdCallback(const void *msg) {
  const auto *t = (const geometry_msgs__msg__Twist *)msg;
  targetLinear = t->linear.x; targetAngular = t->angular.z; lastCmdMs = millis();
}

void applyDrive() {
  uint32_t now = millis();
  bool cmdFresh = now - lastCmdMs <= CMD_TIMEOUT_MS;
  bool sensorFresh = haveRange && now - lastRangeMs <= SENSOR_TIMEOUT_MS;
  float v = cmdFresh ? targetLinear : 0.0f;
  float w = cmdFresh ? targetAngular : 0.0f;
  // The single range sensor faces forward; missing/stale data also blocks forward motion.
  if (v > 0 && (!sensorFresh || rangeM <= FRONT_STOP_M)) v = 0;
  v = constrain(v, -MAX_LINEAR, MAX_LINEAR);
  w = constrain(w, -MAX_ANGULAR, MAX_ANGULAR);
  float left = constrain((v - w * TRACK_WIDTH * 0.5f) / MAX_LINEAR, -1.0f, 1.0f);
  float right = constrain((v + w * TRACK_WIDTH * 0.5f) / MAX_LINEAR, -1.0f, 1.0f);
  setMotor(frontLeft, left); setMotor(rearLeft, left);
  setMotor(frontRight, right); setMotor(rearRight, right);
}

void calibrateGyro() {
  int64_t sx = 0, sy = 0, sz = 0; uint8_t b[14]; int valid = 0;
  for (int i = 0; i < CAL_SAMPLES; ++i) {
    if (readRegs(0x3B, b, sizeof(b))) {
      sx += signed16(b, 8); sy += signed16(b, 10); sz += signed16(b, 12); ++valid;
    }
    delay(3);
  }
  if (valid < CAL_SAMPLES / 2) fatalError();
  gyroBiasX = (float)sx / valid; gyroBiasY = (float)sy / valid; gyroBiasZ = (float)sz / valid;
}

void initImu() {
  uint8_t id = 0;
  if (!readRegs(0x75, &id, 1) || id != 0x68) fatalError();
  writeReg(0x6B, 0x00); // Wake up.
  writeReg(0x1B, 0x00); // Gyro ±250 degrees/s.
  writeReg(0x1C, 0x00); // Accelerometer ±2 g.
  delay(100);
  calibrateGyro(); // Keep the robot still during startup calibration.
}

void stamp(builtin_interfaces__msg__Time &t) {
  int64_t ms = rmw_uros_epoch_millis();
  t.sec = ms > 0 ? (int32_t)(ms / 1000) : 0;
  t.nanosec = ms > 0 ? (uint32_t)((ms % 1000) * 1000000LL) : 0;
}

void publishImu() {
  uint8_t b[14]; if (!readRegs(0x3B, b, sizeof(b))) return;
  float ax = signed16(b, 0) / 16384.0f * 9.80665f;
  float ay = signed16(b, 2) / 16384.0f * 9.80665f;
  float az = signed16(b, 4) / 16384.0f * 9.80665f;
  constexpr float DEG_RAD = 0.01745329252f;
  float gx = (signed16(b, 8) - gyroBiasX) / 131.0f * DEG_RAD;
  float gy = (signed16(b, 10) - gyroBiasY) / 131.0f * DEG_RAD;
  float gz = (signed16(b, 12) - gyroBiasZ) / 131.0f * DEG_RAD;
  uint32_t now = millis();
  float dt = prevImuMs ? constrain((now - prevImuMs) / 1000.0f, 0.001f, 0.05f) : 0.01f;
  prevImuMs = now;
  float accelRoll = atan2f(ay, az);
  float accelPitch = atan2f(-ax, sqrtf(ay * ay + az * az));
  roll = 0.98f * (roll + gx * dt) + 0.02f * accelRoll;
  pitch = 0.98f * (pitch + gy * dt) + 0.02f * accelPitch;
  yaw += gz * dt; // Gyro-integrated yaw drifts; it is not an absolute heading.
  float cr = cosf(roll * 0.5f), sr = sinf(roll * 0.5f);
  float cp = cosf(pitch * 0.5f), sp = sinf(pitch * 0.5f);
  float cy = cosf(yaw * 0.5f), sy = sinf(yaw * 0.5f);
  stamp(imuMsg.header.stamp);
  imuMsg.orientation.x = sr * cp * cy - cr * sp * sy;
  imuMsg.orientation.y = cr * sp * cy + sr * cp * sy;
  imuMsg.orientation.z = cr * cp * sy - sr * sp * cy;
  imuMsg.orientation.w = cr * cp * cy + sr * sp * sy;
  imuMsg.angular_velocity.x = gx; imuMsg.angular_velocity.y = gy; imuMsg.angular_velocity.z = gz;
  imuMsg.linear_acceleration.x = ax; imuMsg.linear_acceleration.y = ay; imuMsg.linear_acceleration.z = az;
  rcl_publish(&imuPub, &imuMsg, nullptr);
}

void publishRange() {
  digitalWrite(TRIG_PIN, LOW); delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10); digitalWrite(TRIG_PIN, LOW);
  unsigned long echoUs = pulseIn(ECHO_PIN, HIGH, 25000UL);
  // No echo is represented as max range; disconnect detection is limited on this sensor type.
  rangeM = echoUs == 0 ? rangeMsg.max_range : echoUs * 0.000343f * 0.5f;
  rangeM = constrain(rangeM, rangeMsg.min_range, rangeMsg.max_range);
  haveRange = true; lastRangeMs = millis();
  stamp(rangeMsg.header.stamp); rangeMsg.range = rangeM;
  rcl_publish(&rangePub, &rangeMsg, nullptr);
}

void initMicroRos() {
  IPAddress agentIp(AGENT_IP_0, AGENT_IP_1, AGENT_IP_2, AGENT_IP_3);
  set_microros_wifi_transports(WIFI_SSID, WIFI_PASSWORD, agentIp, AGENT_PORT);
  delay(2000); rmw_uros_sync_session(1000);
  allocator = rcl_get_default_allocator();
  if (rclc_support_init(&support, 0, nullptr, &allocator) != RCL_RET_OK) fatalError();
  if (rclc_node_init_default(&node, "even_robot_esp32", "", &support) != RCL_RET_OK) fatalError();
  if (rclc_subscription_init_default(&cmdSub, &node,
      ROSIDL_GET_MSG_TYPE_SUPPORT(geometry_msgs, msg, Twist), "/cmd_vel") != RCL_RET_OK) fatalError();
  if (rclc_publisher_init_default(&imuPub, &node,
      ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, Imu), "/imu/data") != RCL_RET_OK) fatalError();
  if (rclc_publisher_init_default(&rangePub, &node,
      ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, Range), "/ultrasonic/range") != RCL_RET_OK) fatalError();
  if (!rosidl_runtime_c__String__assign(&imuMsg.header.frame_id, "imu_link") ||
      !rosidl_runtime_c__String__assign(&rangeMsg.header.frame_id, "ultrasonic_link")) fatalError();
  rangeMsg.radiation_type = sensor_msgs__msg__Range__ULTRASOUND;
  rangeMsg.field_of_view = 0.26f; rangeMsg.min_range = 0.02f; rangeMsg.max_range = 4.0f;
  if (rclc_executor_init(&executor, &support.context, 1, &allocator) != RCL_RET_OK) fatalError();
  if (rclc_executor_add_subscription(&executor, &cmdSub, &cmdMsg, cmdCallback, ON_NEW_DATA) != RCL_RET_OK) fatalError();
}

void setup() {
  initMotor(frontLeft); initMotor(rearLeft); initMotor(frontRight); initMotor(rearRight); stopAll();
  pinMode(TRIG_PIN, OUTPUT); pinMode(ECHO_PIN, INPUT); digitalWrite(TRIG_PIN, LOW);
  Wire.begin(SDA_PIN, SCL_PIN);
  initImu(); initMicroRos();
  lastCmdMs = millis(); lastImuMs = millis(); lastRangePubMs = millis();
}

void loop() {
  uint32_t now = millis();
  rclc_executor_spin_some(&executor, RCL_MS_TO_NS(5));
  if (now - lastRangePubMs >= RANGE_PERIOD_MS) { lastRangePubMs = now; publishRange(); }
  if (now - lastImuMs >= IMU_PERIOD_MS) { lastImuMs = now; publishImu(); }
  applyDrive();
  delay(2);
}
