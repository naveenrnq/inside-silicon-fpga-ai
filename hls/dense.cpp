// EP10: one fully connected layer in HLS style C++ (ap_fixed types).
// Vitis HLS would turn this into hardware; here we only run C simulation with g++.
#include "ap_fixed.h"
#ifdef USE_RND   // round to nearest, saturate on overflow
typedef ap_fixed<16, 6, AP_RND, AP_SAT> data_t;
typedef ap_fixed<8, 2, AP_RND, AP_SAT>  weight_t;
#else            // default: truncate (drop the extra bits), wrap on overflow
typedef ap_fixed<16, 6> data_t;    // 16 bits, 6 of them integer bits
typedef ap_fixed<8, 2>  weight_t;  // 8-bit weights
#endif
typedef ap_fixed<24, 10> acc_t;    // wider accumulator

template <int N_IN, int N_OUT>
void dense(const data_t x[N_IN], data_t y[N_OUT],
           const weight_t w[N_OUT][N_IN], const data_t b[N_OUT]) {
OUT:
  for (int o = 0; o < N_OUT; o++) {
#pragma HLS PIPELINE II=1
    acc_t acc = b[o];
  IN:
    for (int i = 0; i < N_IN; i++) {
#pragma HLS UNROLL
      acc += x[i] * w[o][i];
    }
    y[o] = acc > 0 ? (data_t)acc : (data_t)0;   // ReLU
  }
}
