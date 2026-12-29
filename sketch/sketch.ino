#include "ArduinoGraphics.h"
#include "Arduino_LED_Matrix.h"
#include <Arduino_RouterBridge.h>

ArduinoLEDMatrix matrix;

unsigned long ultimaActualizacion = 0;
int velocidad = 100; // 0 = apagado, 1 = muy lento, 100 = muy rápido
bool necesitaActualizar = true;

void setBrillo(int nuevoValor) {
  if (nuevoValor >= 0 && nuevoValor <= 100) {
    if (velocidad != nuevoValor) {
      velocidad = nuevoValor;
      necesitaActualizar = true;
    }
  }
}

void setup() {
  matrix.begin();
  Bridge.begin();
  Bridge.provide("set_brillo", setBrillo);
}

void loop() {
  unsigned long ahora = millis();

  if (necesitaActualizar) {
    necesitaActualizar = false;
    ultimaActualizacion = ahora;
    mostrarNombre();
    return;
  }

  // Ajusta el tiempo de espera según la velocidad para que no se corte el texto
  unsigned long intervalo = (velocidad == 0) ? 1000 : map(velocidad, 1, 100, 9000, 3200);

  if (ahora - ultimaActualizacion >= intervalo) {
    ultimaActualizacion = ahora;
    mostrarNombre();
  }
}

void mostrarNombre() {
  matrix.clear();

  if (velocidad == 0) {
    return;
  }

  // En textScrollSpeed, un número menor = más rápido, mayor = más lento
  int scrollDelay = map(velocidad, 1, 100, 140, 30);

  matrix.beginDraw();
  matrix.stroke(0xFFFFFFFF);
  matrix.textScrollSpeed(scrollDelay);
  const char texto[] = "   MARIA   ";
  matrix.textFont(Font_5x7);
  matrix.beginText(0, 1, 0xFFFFFF);
  matrix.println(texto);
  matrix.endText(SCROLL_LEFT);
  matrix.endDraw();
}