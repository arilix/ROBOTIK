// ============================================================================
// Kode 5.2: Uji motor dan sensor TANPA ROS (pin sama dengan mobile_robot_ros)
// Tujuan : memastikan keempat roda berputar maju serentak dan HC-SR04 terbaca.
// Pakai  : upload, buka Serial Monitor 115200 baud. Roda harus terangkat.
// Catatan: sketch ini belum dikompilasi pada board fisik.
// ============================================================================
#define ENA 25
#define IN1 18
#define IN2 19
#define ENB 26
#define IN3 21
#define IN4 22
#define TRIG 32
#define ECHO 35

#define PWM_FREQ 1000
#define PWM_RES 8
#define CH_L 0
#define CH_R 1
#define TEST_PWM 120   // mulai rendah; naikkan bila motor belum berputar

void pwmInit() {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcAttach(ENA, PWM_FREQ, PWM_RES);
  ledcAttach(ENB, PWM_FREQ, PWM_RES);
#else
  ledcSetup(CH_L, PWM_FREQ, PWM_RES); ledcAttachPin(ENA, CH_L);
  ledcSetup(CH_R, PWM_FREQ, PWM_RES); ledcAttachPin(ENB, CH_R);
#endif
}

void pwmWrite(int l, int r) {
#if ESP_ARDUINO_VERSION_MAJOR >= 3
  ledcWrite(ENA, l); ledcWrite(ENB, r);
#else
  ledcWrite(CH_L, l); ledcWrite(CH_R, r);
#endif
}

// dirL/dirR: 1 = maju, -1 = mundur, 0 = berhenti
void drive(int dirL, int dirR) {
  digitalWrite(IN1, dirL > 0); digitalWrite(IN2, dirL < 0);
  digitalWrite(IN3, dirR > 0); digitalWrite(IN4, dirR < 0);
  pwmWrite(dirL ? TEST_PWM : 0, dirR ? TEST_PWM : 0);
}

float readDist() {
  digitalWrite(TRIG, LOW); delayMicroseconds(2);
  digitalWrite(TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG, LOW);
  long t = pulseIn(ECHO, HIGH, 30000);
  return (t == 0) ? -1.0f : (t * 0.034f) / 2.0f;
}

void step(const char* name, int dl, int dr, int ms) {
  Serial.println(name);
  drive(dl, dr);
  delay(ms);
  drive(0, 0);
  delay(800);
}

void setup() {
  Serial.begin(115200);
  pinMode(IN1, OUTPUT); pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT); pinMode(IN4, OUTPUT);
  pinMode(TRIG, OUTPUT); pinMode(ECHO, INPUT);
  pwmInit(); drive(0, 0);
  delay(2000);
}

void loop() {
  step("MAJU: 4 roda harus maju serentak", 1, 1, 1500);
  step("MUNDUR", -1, -1, 1500);
  step("PUTAR KIRI: kiri mundur, kanan maju", -1, 1, 1000);
  step("PUTAR KANAN: kiri maju, kanan mundur", 1, -1, 1000);
  for (int i = 0; i < 5; i++) {
    Serial.print("Jarak (cm): ");
    Serial.println(readDist());
    delay(400);
  }
}
