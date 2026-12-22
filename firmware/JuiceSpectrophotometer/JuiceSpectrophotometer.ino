#include <Wire.h>
#include <string.h>
#include <SparkFun_AS7343.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include "JuicePrediction.h"
// Reconstructed from known working setup; original sketch settings take priority.
// v1 = original frozen model, true = exploratory ridge regression (same classifier).
const bool USE_EXPLORATORY_RIDGE = false;
const int N=11, SAMPLE_READINGS=25;
const int wavelengths[N]={405,425,450,475,515,550,555,600,640,690,745};
const sfe_as7343_channel_t channels[N]={CH_PURPLE_F1_405NM,CH_DARK_BLUE_F2_425NM,CH_BLUE_FZ_450NM,CH_LIGHT_BLUE_F3_475NM,CH_BLUE_F4_515NM,CH_GREEN_F5_550NM,CH_GREEN_FY_555NM,CH_ORANGE_FXL_600NM,CH_BROWN_F6_640NM,CH_RED_F7_690NM,CH_DARK_RED_F8_745NM};
SfeAS7343ArdI2C mySensor;
Adafruit_SSD1306 display(128,64,&Wire,-1);
float dark[N]={0}, blank[N]={0}, readings[N], absorbance[N];
bool calibrated=false,oledOK=false;
JuiceML::Accumulator ml;
void message(const char* a,const char* b=""){
 if(!oledOK)return; display.clearDisplay();display.setTextColor(SSD1306_WHITE);display.setTextSize(1);display.setCursor(0,0);display.println(a);display.println(b);display.display();
}
bool readSpectrum(){
 if(!mySensor.readSpectraDataFromSensor())return false;
 for(int i=0;i<N;i++)readings[i]=mySensor.getChannelData(channels[i]);return true;
}
void calculateAbsorbance(){
 for(int i=0;i<N;i++){float x=readings[i]-dark[i],ref=blank[i]-dark[i];absorbance[i]=(x>0&&ref>0&&readings[i]<999)?-log10f(x/ref):NAN;}
}
void calibrateBlank(){
 calibrated=false;float totals[N]={0};message("Water blank","Calibrating...");
 for(int r=0;r<SAMPLE_READINGS;r++){if(!readSpectrum()){Serial.println("Blank read failed; repeat b");message("Blank failed","Repeat b");return;}for(int i=0;i<N;i++)totals[i]+=readings[i];delay(500);}
 for(int i=0;i<N;i++){blank[i]=totals[i]/SAMPLE_READINGS;if(blank[i]<=dark[i]||blank[i]>=999){Serial.println("Invalid blank; repeat b");message("Invalid blank","Repeat b");return;}}
 calibrated=true;Serial.print("Blank reference:");for(int i=0;i<N;i++){Serial.print(',');Serial.print(blank[i],2);}Serial.println();Serial.println("Blank calibration complete");message("Blank calibrated","Insert sample; m");
}
void showResult(const JuiceML::Result& r){
 if(r.status!=JuiceML::ACCEPTED){
  const char* why=r.status==JuiceML::LOW_SIGNAL?"Blank / weak signal":r.status==JuiceML::INVALID?"Invalid channel":"Incomplete sample";
  Serial.print("Prediction: rejected - ");Serial.println(why);
  message("UNIDENTIFIED",why);return;
 }
 Serial.print("Prediction: ");Serial.println(JuiceML::names[r.juice]);
 Serial.print("Model: ");Serial.println(USE_EXPLORATORY_RIDGE?"v2 exploratory / guard 0.05":"v1 frozen / guard 0.05");
 Serial.print("Estimated label (%): ");Serial.println(r.concentration,3);
 if(!r.inRange)Serial.println("Warning: outside training range");
 if(r.lowRaw)Serial.println("Warning: low intensity");
 if(!oledOK)return;
 display.clearDisplay();display.setTextColor(SSD1306_WHITE);display.setTextWrap(false);
 display.setTextSize(1);display.setCursor(0,0);display.println("SAMPLE RESULT");
 display.drawFastHLine(0,10,128,SSD1306_WHITE);
 const char* name=JuiceML::names[r.juice];
 display.setTextSize(strlen(name)>10?1:2);display.setCursor(0,14);display.println(name);
 display.setTextSize(1);display.setCursor(0,34);
 if(!r.inRange){display.println("Outside 2.5-10% range");display.println("No reliable conc.");}
 else if(r.lowRaw){display.println("Low intensity");display.println("No reliable conc.");}
 else{display.print("Est. label: ");display.print(r.concentration,1);display.println("%");}
 if(!r.inRange&&r.lowRaw)display.println("Low intensity");
 else if(r.juice==0&&r.inRange&&!r.lowRaw)display.println("Apple: use caution");
 display.display();display.setTextWrap(true);
}
void measureSample(){
 if(!calibrated){Serial.println("Calibrate first: b");message("Calibrate first","Water blank; b");return;}
 ml.reset();message("Collecting","25 spectra...");Serial.println("===== START SAMPLE =====");
 for(int r=0;r<SAMPLE_READINGS;r++){
  if(!readSpectrum()){Serial.println("===== END SAMPLE =====");Serial.println("Read failed; incomplete sample");message("Read failed","Repeat m");return;}
  calculateAbsorbance();ml.add(readings,absorbance);
  for(int i=0;i<N;i++){Serial.print(wavelengths[i]);Serial.print("nm:");Serial.print((unsigned)readings[i]);Serial.print(",A:");Serial.print(absorbance[i],4);if(i<N-1)Serial.print('\t');}Serial.println();delay(500);
 }
 Serial.println("===== END SAMPLE =====");Serial.println("25 readings collected");showResult(ml.finish(USE_EXPLORATORY_RIDGE));
}
void setup(){
 Serial.begin(115200);Wire.begin();oledOK=display.begin(SSD1306_SWITCHCAPVCC,0x3C);message("Starting AS7343");
 if(!mySensor.begin()){Serial.println("AS7343 not found");message("AS7343 not found");while(true)delay(1000);}
 mySensor.powerOn();mySensor.setAutoSmux(AUTOSMUX_18_CHANNELS);mySensor.setAgain(AGAIN_64);mySensor.ledOff();mySensor.enableSpectralMeasurement();
 message("Insert water blank","Send b to calibrate");Serial.println("b=blank, m=measure, r=OLED reset");
}
void loop(){if(!Serial.available())return;char c=Serial.read();if(c=='b')calibrateBlank();else if(c=='m')measureSample();else if(c=='r'){oledOK=display.begin(SSD1306_SWITCHCAPVCC,0x3C);message("OLED refreshed",calibrated?"Insert sample; m":"Water blank; b");}}
