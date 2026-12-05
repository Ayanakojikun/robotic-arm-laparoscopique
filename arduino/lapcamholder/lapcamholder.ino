/*
 * LapCamHolder - firmware Arduino Uno
 *
 * Recoit des consignes du Raspberry Pi par liaison serie (115200 bauds)
 * et pilote :
 *   - 4 servomoteurs via la carte PCA9685 (bus I2C, adresse 0x40)
 *   - le moteur pas a pas 28BYJ-48 (insertion / retrait) via le driver ULN2003
 *
 * Protocole (une commande par ligne, ASCII) :
 *   J,<canal>,<angle>   angle en degres pour le servomoteur du canal donne
 *   S,<pas>             pas relatifs du moteur d'insertion (+ inserer, - retirer)
 *   H                   retour a la position de reference
 *   X                   arret : les servos gardent leur position, le pas a pas s'arrete
 *
 * Securite : les butees logicielles sont verifiees ICI aussi, meme si le
 * Raspberry Pi les applique deja (une trame erronee ne peut pas forcer une articulation).
 *
 * Bibliotheques : "Adafruit PWM Servo Driver Library" (gestionnaire de bibliotheques),
 *                 Stepper (incluse avec l'IDE Arduino).
 */
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>
#include <Stepper.h>

// ---- Servomoteurs (PCA9685) ----
Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);
const uint8_t SERVO_FREQ = 50;          // Hz, standard servomoteurs
// Largeurs d'impulsion en "ticks" PCA9685 (4096 par periode de 20 ms).
// 102 ~ 0,5 ms et 512 ~ 2,5 ms : a ajuster si un servo bute avant 0 ou 180 deg.
const uint16_t PULSE_MIN = 102;
const uint16_t PULSE_MAX = 512;

const uint8_t NUM_JOINTS = 4;
// Ordre : epaule (DS51150), coude (DS3240), poignet haut/bas (MG996R), poignet gauche/droite (MG996R)
const uint8_t  CHANNEL[NUM_JOINTS]  = {0, 1, 2, 3};
const uint8_t  HOME_DEG[NUM_JOINTS] = {90, 90, 90, 90};
const uint8_t  MIN_DEG[NUM_JOINTS]  = {30, 20, 10, 10};
const uint8_t  MAX_DEG[NUM_JOINTS]  = {150, 160, 170, 170};
uint8_t currentDeg[NUM_JOINTS];

// ---- Moteur pas a pas 28BYJ-48 + ULN2003 ----
const int STEPS_PER_REV = 2048;
// Ordre IN1, IN3, IN2, IN4 exige par la bibliotheque Stepper pour le 28BYJ-48
Stepper insertion(STEPS_PER_REV, 8, 10, 9, 11);
const uint8_t STEPPER_PINS[4] = {8, 9, 10, 11};

// ---- Lecture serie ----
char line[24];
uint8_t lineLen = 0;

uint16_t degToPulse(uint8_t deg) {
  return map(deg, 0, 180, PULSE_MIN, PULSE_MAX);
}

int jointIndex(uint8_t channel) {
  for (uint8_t i = 0; i < NUM_JOINTS; i++) {
    if (CHANNEL[i] == channel) return i;
  }
  return -1;
}

void setJoint(uint8_t idx, int deg) {
  deg = constrain(deg, MIN_DEG[idx], MAX_DEG[idx]);   // butee logicielle
  currentDeg[idx] = deg;
  pwm.setPWM(CHANNEL[idx], 0, degToPulse(deg));
}

void goHome() {
  for (uint8_t i = 0; i < NUM_JOINTS; i++) setJoint(i, HOME_DEG[i]);
}

void releaseStepper() {
  // Coupe les bobines : evite l'echauffement du 28BYJ-48 a l'arret
  for (uint8_t i = 0; i < 4; i++) digitalWrite(STEPPER_PINS[i], LOW);
}

void handleLine(char *cmd) {
  switch (cmd[0]) {
    case 'J': {                                  // J,<canal>,<angle>
      int channel, deg;
      if (sscanf(cmd, "J,%d,%d", &channel, &deg) == 2) {
        int idx = jointIndex(channel);
        if (idx >= 0) setJoint(idx, deg);
      }
      break;
    }
    case 'S': {                                  // S,<pas>
      int steps;
      if (sscanf(cmd, "S,%d", &steps) == 1) {
        steps = constrain(steps, -256, 256);     // un ordre ne peut pas lancer une course entiere
        insertion.step(steps);
        releaseStepper();
      }
      break;
    }
    case 'H':
      goHome();
      break;
    case 'X':
      releaseStepper();                          // les servos gardent leur position
      break;
    default:
      break;                                     // trame inconnue : ignoree
  }
}

void setup() {
  Serial.begin(115200);
  pwm.begin();
  pwm.setOscillatorFrequency(27000000);
  pwm.setPWMFreq(SERVO_FREQ);
  delay(10);
  insertion.setSpeed(10);                        // tr/min, vitesse sure pour le 28BYJ-48
  goHome();
  releaseStepper();
  Serial.println("LapCamHolder pret");
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n' || c == '\r') {
      if (lineLen > 0) {
        line[lineLen] = '\0';
        handleLine(line);
        lineLen = 0;
      }
    } else if (lineLen < sizeof(line) - 1) {
      line[lineLen++] = c;
    } else {
      lineLen = 0;                               // ligne trop longue : rejetee
    }
  }
}
