#include <Wire.h>
void setup(){Serial.begin(115200);Wire.begin();delay(2000);}
void loop(){for(uint8_t a=1;a<127;a++){Wire.beginTransmission(a);if(Wire.endTransmission()==0){Serial.print("Found 0x");Serial.println(a,HEX);}}Serial.println("Scan complete");delay(3000);}
