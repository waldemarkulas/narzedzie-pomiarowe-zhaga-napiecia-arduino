// Tester Zhaga / D4i: DALI (~16 V) i AUX 24 V, wspólny minus.
// Arduino Nano + ADS1115. Biblioteka: "Adafruit ADS1X15" (Menedżer bibliotek).
//
// Komendy (115200 baud, zakończone Enter):
//   ID?                  -> ZHAGA-TESTER;1.0
//   TEST A | B | ALL     -> pomiar (A = 16 V, B = 24 V)
//   LIM A|B min max      -> ustaw limity w woltach (do restartu)
//   LOAD 0|1             -> wyłącz / włącz test pod obciążeniem
#include <Wire.h>
#include <Adafruit_ADS1X15.h>

const uint8_t PIN_START = 2;   // przycisk do GND
const uint8_t PIN_LOAD_A = 5;  // bramka MOSFET, obciążenie 16 V
const uint8_t PIN_LOAD_B = 6;  // bramka MOSFET, obciążenie 24 V
const uint8_t PIN_PASS = 8;
const uint8_t PIN_FAIL = 9;

const float DIVIDER = (100.0 + 15.0) / 15.0;  // 100k / 15k

struct Channel {
  char name;
  uint8_t adc;
  uint8_t loadPin;
  float vmin, vmax;
  float cal;  // kalibracja: napięcie z multimetru / napięcie z testera
};

Channel chA = {'A', 0, PIN_LOAD_A, 12.0, 20.5, 1.000};  // DALI
Channel chB = {'B', 1, PIN_LOAD_B, 21.6, 26.4, 1.000};  // AUX 24 V

Adafruit_ADS1115 ads;
bool adcOk = false;
bool useLoad = true;
char line[40];
uint8_t len = 0;

void measure(const Channel &c, float &avg, float &lo, float &hi) {
  float sum = 0;
  lo = 1000;
  hi = -1000;
  for (uint8_t i = 0; i < 32; i++) {
    float v = ads.computeVolts(ads.readADC_SingleEnded(c.adc)) * DIVIDER * c.cal;
    sum += v;
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  avg = sum / 32;
}

bool inRange(const Channel &c, float v) { return v >= c.vmin && v <= c.vmax; }

// Wypisuje: RES;kanał;bez_obc;min;max;pod_obc;PASS|FAIL
bool testChannel(const Channel &c) {
  float v, lo, hi, vl = -1, a, b;
  delay(300);
  measure(c, v, lo, hi);
  bool ok = inRange(c, v);
  if (useLoad && ok) {  // nie obciążamy wyjścia z błędnym napięciem
    digitalWrite(c.loadPin, HIGH);
    delay(300);
    measure(c, vl, a, b);
    digitalWrite(c.loadPin, LOW);
    ok = inRange(c, vl);
  }
  Serial.print(F("RES;"));
  Serial.print(c.name);
  Serial.print(';');
  Serial.print(v, 2);
  Serial.print(';');
  Serial.print(lo, 2);
  Serial.print(';');
  Serial.print(hi, 2);
  Serial.print(';');
  Serial.print(vl, 2);  // -1.00 = nie mierzono
  Serial.println(ok ? F(";PASS") : F(";FAIL"));
  return ok;
}

void runTest(bool a, bool b) {
  digitalWrite(PIN_PASS, LOW);
  digitalWrite(PIN_FAIL, LOW);
  if (!adcOk) {
    Serial.println(F("ERR;ADS1115"));
    digitalWrite(PIN_FAIL, HIGH);
    return;
  }
  bool ok = true;
  if (a) ok = testChannel(chA) && ok;
  if (b) ok = testChannel(chB) && ok;
  digitalWrite(ok ? PIN_PASS : PIN_FAIL, HIGH);
  Serial.println(ok ? F("END;PASS") : F("END;FAIL"));
}

void handle(char *cmd) {
  char *w = strtok(cmd, " ");
  if (!w) return;
  if (!strcmp(w, "ID?")) {
    Serial.println(F("ZHAGA-TESTER;1.0"));
  } else if (!strcmp(w, "TEST")) {
    char *p = strtok(NULL, " ");
    if (p && !strcmp(p, "A")) runTest(true, false);
    else if (p && !strcmp(p, "B")) runTest(false, true);
    else if (p && !strcmp(p, "ALL")) runTest(true, true);
    else Serial.println(F("ERR;ARG"));
  } else if (!strcmp(w, "LIM")) {
    char *p = strtok(NULL, " ");
    char *mn = strtok(NULL, " ");
    char *mx = strtok(NULL, " ");
    if (!p || !mn || !mx || (strcmp(p, "A") && strcmp(p, "B"))) {
      Serial.println(F("ERR;ARG"));
      return;
    }
    Channel &c = (*p == 'A') ? chA : chB;
    c.vmin = atof(mn);
    c.vmax = atof(mx);
    Serial.println(F("OK"));
  } else if (!strcmp(w, "LOAD")) {
    char *p = strtok(NULL, " ");
    if (!p) {
      Serial.println(F("ERR;ARG"));
      return;
    }
    useLoad = atoi(p) != 0;
    Serial.println(F("OK"));
  } else {
    Serial.println(F("ERR;CMD"));
  }
}

void setup() {
  pinMode(PIN_LOAD_A, OUTPUT);
  pinMode(PIN_LOAD_B, OUTPUT);
  pinMode(PIN_PASS, OUTPUT);
  pinMode(PIN_FAIL, OUTPUT);
  pinMode(PIN_START, INPUT_PULLUP);
  Serial.begin(115200);
  adcOk = ads.begin();
  ads.setGain(GAIN_ONE);  // zakres ±4,096 V
}

void loop() {
  while (Serial.available()) {
    char ch = Serial.read();
    if (ch == '\n' || ch == '\r') {
      line[len] = 0;
      if (len) handle(line);
      len = 0;
    } else if (len < sizeof(line) - 1) {
      line[len++] = ch;
    }
  }
  if (digitalRead(PIN_START) == LOW) {
    delay(30);
    if (digitalRead(PIN_START) == LOW) {
      Serial.println(F("BTN"));
      runTest(true, true);
      while (digitalRead(PIN_START) == LOW) delay(10);
    }
  }
}
