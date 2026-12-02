// ============================================================================
// Kode 6.1: Firmware micro-ROS Mobile Robot 4 Roda (ESP32 DevKit V1)
// Transport : USB Serial 115200 baud (micro-ROS Agent mode serial)
// Publisher : /ultrasonic_distance (std_msgs/msg/Float32, dalam cm)
// Subscriber: /cmd_vel             (geometry_msgs/msg/Twist)
//
// Pengaturan Arduino IDE:
// - Board            : ESP32 Dev Module (Core 2.x atau 3.x)
// - Partition Scheme : Huge APP (3MB No OTA/1MB SPIFFS)
// - Library          : micro_ros_arduino (v2.0.7-humble)
// ============================================================================

#include <micro_ros_arduino.h>
#include <rcl/rcl.h>
#include <rcl/error_handling.h>
#include <rclc/rclc.h>
#include <rclc/executor.h>
#include <std_msgs/msg/float32.h>
#include <geometry_msgs/msg/twist.h>

// -- Pin ---------------------------------------------------------
// Channel A (ENA/IN1/IN2 -> OUT1/OUT2): 2x motor kiri (depan + belakang, paralel)
// Channel B (ENB/IN3/IN4 -> OUT3/OUT4): 2x motor kanan (depan + belakang, paralel)
#define ENA 25
#define IN1 18
#define IN2 19
#define ENB 26
#define IN3 21
#define IN4 22
#define TRIG 32
#define ECHO 35   // input-only; sinyal 5V HARUS lewat pembagi tegangan 1k/2k
#define LED 2

// -- PWM ---------------------------------------------------------
#define PWM_FREQ 1000
#define PWM_RES 8
#define CH_L 0    // kanal LEDC untuk core 2.x
#define CH_R 1

// Penyesuaian baterai Li-Ion:
// - 2S (~7,4 - 8,4 V)   : V_MAX 170 - 200
// - 3S (~11,1 - 12,6 V) : turunkan V_MAX ke 130 - 150 agar motor 6 V aman
#define V_MAX 200
#define V_MIN 80      // PWM terkecil yang masih memutar motor (dead zone)
#define DEAD 0.05f    // perintah |v| di bawah ini dianggap nol

// -- Safety watchdog ---------------------------------------------
#define CMD_TIMEOUT_MS 500
unsigned long lastCmdTime = 0;

// -- Objek micro-ROS ---------------------------------------------
rcl_publisher_t           pub;
rcl_subscription_t        sub;
std_msgs__msg__Float32    msg_dist;
geometry_msgs__msg__Twist msg_cmd;
rclc_executor_t           exec;
rclc_support_t            supp;
rcl_allocator_t           alloc;
rcl_node_t                node;
rcl_timer_t               timer;

#define CHECK(fn) { if ((fn) != RCL_RET_OK) { errLoop(); } }
#define SOFTCHECK(fn) { (fn); }

// -- Helper (kompatibel ESP32 Arduino Core 2.x dan 3.x) ----------
void pwmInit() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(ENA, PWM_FREQ, PWM_RES);
  ledcAttach(ENB, PWM_FREQ, PWM_RES);
#else
  ledcSetup(CH_L, PWM_FREQ, PWM_RES);
  ledcAttachPin(ENA, CH_L);
  ledcSetup(CH_R, PWM_FREQ, PWM_RES);
  ledcAttachPin(ENB, CH_R);
#endif
}

void pwmWriteMotors(int pL, int pR) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(ENA, pL);
  ledcWrite(ENB, pR);
#else
  ledcWrite(CH_L, pL);
  ledcWrite(CH_R, pR);
#endif
}

void motorStop() {
  pwmWriteMotors(0, 0);
  digitalWrite(IN1, LOW); digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW); digitalWrite(IN4, LOW);
}

void motorSet(int pL, bool fL, int pR, bool fR) {
  digitalWrite(IN1, fL ? HIGH : LOW);
  digitalWrite(IN2, fL ? LOW : HIGH);
  digitalWrite(IN3, fR ? HIGH : LOW);
  digitalWrite(IN4, fR ? LOW : HIGH);
  pwmWriteMotors(pL, pR);
}

// Ubah |v| (0..1) menjadi PWM V_MIN..V_MAX; di bawah DEAD hasilnya 0.
int toPWM(float v) {
  float a = fabsf(v);
  if (a < DEAD) return 0;
  return (int)map((long)(a * 1000), (long)(DEAD * 1000), 1000, V_MIN, V_MAX);
}

// Jarak depan dalam cm; -1 bila tidak ada echo dalam 30 ms.
float readDist() {
  digitalWrite(TRIG, LOW); delayMicroseconds(2);
  digitalWrite(TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  long t = pulseIn(ECHO, HIGH, 30000);
  return (t == 0) ? -1.0f : (t * 0.034f) / 2.0f;
}

void errLoop() {
  motorStop();
  while (1) { digitalWrite(LED, !digitalRead(LED)); delay(100); }
}

// -- Callback timer 100 ms: publish jarak ------------------------
void timerCB(rcl_timer_t* t, int64_t last) {
  RCLC_UNUSED(last);
  if (!t) return;
  msg_dist.data = readDist();
  SOFTCHECK(rcl_publish(&pub, &msg_dist, NULL));
}

// -- Callback terima /cmd_vel ------------------------------------
void cmdCB(const void* in) {
  const geometry_msgs__msg__Twist* m = (const geometry_msgs__msg__Twist*)in;
  float lin = m->linear.x;
  float ang = m->angular.z;

  // Differential drive mixing: 2 roda kiri dan 2 roda kanan
  float vL = constrain(lin - ang, -1.0f, 1.0f);
  float vR = constrain(lin + ang, -1.0f, 1.0f);
  motorSet(toPWM(vL), vL >= 0, toPWM(vR), vR >= 0);
  lastCmdTime = millis();
}

void setup() {
  Serial.begin(115200);
  pinMode(LED, OUTPUT);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  pwmInit(); motorStop();
  pinMode(TRIG, OUTPUT); pinMode(ECHO, INPUT);

  set_microros_transports();
  delay(2000);

  alloc = rcl_get_default_allocator();
  CHECK(rclc_support_init(&supp, 0, NULL, &alloc));
  CHECK(rclc_node_init_default(&node, "mobile_robot_node", "", &supp));

  CHECK(rclc_publisher_init_default(&pub, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Float32),
    "ultrasonic_distance"));

  CHECK(rclc_subscription_init_default(&sub, &node,
    ROSIDL_GET_MSG_TYPE_SUPPORT(geometry_msgs, msg, Twist),
    "cmd_vel"));

  CHECK(rclc_timer_init_default(&timer, &supp,
    RCL_MS_TO_NS(100), timerCB));

  CHECK(rclc_executor_init(&exec, &supp.context, 2, &alloc));
  CHECK(rclc_executor_add_timer(&exec, &timer));
  CHECK(rclc_executor_add_subscription(&exec, &sub,
    &msg_cmd, &cmdCB, ON_NEW_DATA));

  Serial.println("ROBOT ONLINE");
  for (int i = 0; i < 3; i++) {
    digitalWrite(LED, HIGH); delay(150);
    digitalWrite(LED, LOW); delay(150);
  }
  lastCmdTime = millis();
}

void loop() {
  if (millis() - lastCmdTime > CMD_TIMEOUT_MS) motorStop();
  SOFTCHECK(rclc_executor_spin_some(&exec, RCL_MS_TO_NS(100)));
}
