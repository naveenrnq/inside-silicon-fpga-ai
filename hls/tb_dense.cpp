// C simulation testbench: compare the fixed point layer with plain double maths.
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include "dense.cpp"
const int NI = 16, NO = 8;
int main() {
  srand(7);
  data_t x[NI]; weight_t w[NO][NI]; data_t b[NO]; data_t y[NO];
  double xd[NI], wd[NO][NI], bd[NO];
  for (int i = 0; i < NI; i++) { xd[i] = (rand() % 2000) / 1000.0; x[i] = xd[i]; xd[i] = x[i].to_double(); }
  for (int o = 0; o < NO; o++) {
    bd[o] = (rand() % 200 - 100) / 1000.0; b[o] = bd[o]; bd[o] = b[o].to_double();
    for (int i = 0; i < NI; i++) { wd[o][i] = (rand() % 2000 - 1000) / 1000.0; w[o][i] = wd[o][i]; }
  }
  dense<NI, NO>(x, y, w, b);
  double worst = 0;
  printf("out  fixed      double     |diff|\n");
  for (int o = 0; o < NO; o++) {
    double ref = bd[o];
    for (int i = 0; i < NI; i++) ref += xd[i] * wd[o][i];
    ref = ref > 0 ? ref : 0;
    double d = fabs(y[o].to_double() - ref); if (d > worst) worst = d;
    printf("y[%d] %9.5f  %9.5f  %.5f\n", o, y[o].to_double(), ref, d);
  }
  printf("worst error %.5f (weights stored in 8 bits, step %.5f)\n", worst, 1.0 / 64);
  return 0;
}
