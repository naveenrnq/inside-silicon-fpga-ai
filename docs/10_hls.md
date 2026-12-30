# 10. High-level synthesis: turning C++ into an FPGA neural network layer

**Video:** episode 10. **Runs on:** your computer with `g++` (Linux, macOS or WSL). **Files:** `hls/dense.cpp`, `hls/tb_dense.cpp`.

No AMD tools are needed for this episode: we run the "C simulation" step ourselves with g++ and the open source `ap_fixed` headers that ship with hls4ml.

## What you will learn

- What HLS does.
- The `ap_fixed` fixed point types and their hidden rounding and overflow modes.
- PIPELINE, UNROLL, ARRAY_PARTITION and interface pragmas.

## 1. What HLS does

You write C or C++ functions; the tool decides the clock cycles and hardware units, and gives you RTL (Verilog/VHDL) packaged as an IP block. The Vitis HLS flow: C simulation → C synthesis → C/RTL co-simulation → export IP → use it in a Vivado block design. C simulation and C synthesis need no licence; the bitstream needs Vivado (the BASIC tier is free).

## 2. Our dense layer

```cpp
template <int N_IN, int N_OUT>
void dense(const data_t x[N_IN], data_t y[N_OUT],
           const weight_t w[N_OUT][N_IN],
           const data_t b[N_OUT]) {
OUT: for (int o = 0; o < N_OUT; o++) {
#pragma HLS PIPELINE II=1
    acc_t acc = b[o];
  IN: for (int i = 0; i < N_IN; i++) {
#pragma HLS UNROLL
      acc += x[i] * w[o][i];
    }
    y[o] = acc > 0 ? (data_t)acc : (data_t)0;   // ReLU
  }
}
```

The types:

```cpp
#include "ap_fixed.h"
typedef ap_fixed<16, 6> data_t;    // 16 bits, 6 before the binary point
typedef ap_fixed<8, 2>  weight_t;  // 8-bit weights, step 1/64
typedef ap_fixed<24, 10> acc_t;    // wider accumulator
```

Every `ap_fixed` has two hidden modes:

| Mode | Default | Alternative |
|---|---|---|
| Quantization (extra fraction bits) | AP_TRN: truncate | AP_RND: round to nearest |
| Overflow (too big) | AP_WRAP: wrap around | AP_SAT: saturate |

The test bench compiles the same layer twice: with the defaults, and with `-DUSE_RND`, which switches the types to `AP_RND, AP_SAT`.

## 3. Run the C simulation

First find the `ap_types` headers inside your hls4ml install:

```bash
source .venv/bin/activate
INC=$(python -c "import hls4ml,os;print(os.path.join(os.path.dirname(hls4ml.__file__),'templates','vivado','ap_types'))")
echo $INC
```

Then compile and run both versions:

```bash
cd hls
g++ -O2 -std=c++14 -I$INC tb_dense.cpp -o tb_trn
g++ -O2 -std=c++14 -DUSE_RND -I$INC tb_dense.cpp -o tb_rnd
./tb_trn
./tb_rnd
cd ..
```

What you should see (our run, also in `results/e10_csim.txt`):

```
== default ap_fixed (truncate)
...
worst error 0.17074 (weights stored in 8 bits, step 0.01562)
== AP_RND, AP_SAT
...
worst error 0.02908 (weights stored in 8 bits, step 0.01562)
```

Same widths, about six times smaller error, just by rounding instead of truncating. Truncation always rounds down, so the errors pile up in one direction across the 16 inputs.

## 4. Pipeline, unroll and partition

| Pragma | Effect |
|---|---|
| `UNROLL` | without: 1 multiplier used 16 times; with: 16 multipliers used once. More area, fewer cycles. |
| `PIPELINE II=1` | start a new output neuron every clock; one result per cycle once the pipeline is full |
| `ARRAY_PARTITION` | a BRAM gives only 2 values per clock; split the weight array across memories to read 16 per clock |

When II = 1 is not possible, the HLS report says why: a loop that needs the previous result, or not enough memory ports.

## 5. Interfaces

| Pragma | Creates | Use |
|---|---|---|
| `INTERFACE s_axilite` | AXI-Lite registers | start, done, scalars |
| `INTERFACE m_axi` | AXI4 master | read/write arrays in DDR |
| `INTERFACE axis` | AXI-Stream ports | data flowing through |

## 6. If you have Vitis HLS installed

Create a project with `dense.cpp` as the source and `tb_dense.cpp` as the test bench, set the part (for example `xck26-sfvc784-2LV-c` for the KV260), then run C simulation, C synthesis (read the latency and resource report), co-simulation and Export RTL. Add the exported IP to a Vivado block design, connect AXI and DMA (episode 4), and build the bitstream.

## Try it yourself

1. Change `weight_t` to `ap_fixed<6,2>` and `ap_fixed<4,2>`. How does the worst error grow with and without rounding?
2. Make `acc_t` narrower (for example `ap_fixed<12,4>`). When do you see wrap-around?

## Recap

- HLS turns C++ into RTL; C simulation and synthesis are free.
- `ap_fixed<W,I>`: choose the widths per signal.
- Default truncation: worst error 0.171. `AP_RND, AP_SAT`: 0.029.

Next: [11_hls4ml.md](11_hls4ml.md)
