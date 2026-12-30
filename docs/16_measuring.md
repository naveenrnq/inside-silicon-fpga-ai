# 16. Measuring an FPGA AI accelerator honestly, and what to build next

**Video:** episode 16. **Runs on:** your computer (`flows/e16_cpu_baseline.py`, about 1 minute), then your board.

## 1. Five numbers worth measuring

| Metric | Measured as |
|---|---|
| Accuracy | full test set, compared with the software model |
| Latency | time for ONE input, end to end |
| Throughput | inputs per second, with the batch size stated |
| Resources | LUT, FF, DSP, BRAM after place and route |
| Energy | joules per inference, with idle power stated |

Throughput is how often a result comes out; latency is how long one result takes. For our FINN estimate (episode 14): 1.02 million images/s, 3.18 µs latency. A pipeline can have high throughput and still take a while for each single answer.

## 2. How to time: our CPU baseline

```bash
source .venv/bin/activate
python flows/e16_cpu_baseline.py
```

The method:

```python
for _ in range(2): net(X[:batch])          # warm-up
for _ in range(reps):                      # reps = 7
    t = time.perf_counter()
    for i in range(0, n_img, batch):
        net(X[i:i + batch])
    times.append(time.perf_counter() - t)
med = statistics.median(times)             # report median + min/max
```

Our result (one Xeon core, float32, 10,000 images):

| Batch | Images per second (median of 7) |
|---|---|
| 1 | 40,415 |
| 10 | 246,359 |
| 100 | 717,653 |
| 1,000 | 1,133,481 |

The same network on the same core is 28 times faster at batch 1,000 than at batch 1. A number without its batch size means very little. Your CPU will give different numbers; that is the point of measuring yourself.

## 3. Reading published results

### FINN (cybersecurity MLP, batch 1,000, from FINN's notebook)

| Line in nw_metrics.txt | Value |
|---|---|
| runtime[ms] | 1.060 |
| pack_input[ms] | 0.060 |
| copy_input_data_to_device[ms] | 0.0024 |
| copy_output_data_from_device[ms] | 0.0005 |
| unpack_output[ms] | 0.377 |

Unpacking the output in Python takes over a third as long as the hardware run itself. Know what is inside your timer.

### DPU (DPU-PYNQ MNIST notebook)

10,000 images in 3.6281 s, printed as 2756 FPS. The loop runs one image at a time from Python, so this measures Python plus the DPU, not the DPU alone. The notebook does not name the board.

### BNN-PYNQ (CIFAR-10 notebook, 2016 to 2018 era)

Hardware: 527 µs per image (1,898 images/s). Software on the board's ARM: 418,664 µs (2.39 images/s). A dramatic ratio, but the software baseline is a slow ARM core.

What a published number needs before you trust it: the board and clock, the batch size and threads, and what is inside the timer (pre-processing? Python? copies?).

## 4. A checklist for a fair comparison

| Rule | Why |
|---|---|
| Same network and accuracy | no hidden shortcuts |
| State the batch size | 1 vs 1,000 can differ 28 times |
| Say what is timed | Python, copies, pre-processing |
| Warm up, repeat, report the median | runs vary; show the spread (min and max) |
| Board, clock, tool versions | so others can reproduce |

Compare on what matters to you: a server CPU is fast in batch but uses many watts; an edge FPGA uses a few watts and wins at batch-1 latency.

## 5. Measuring on your board

- **Accuracy:** run the whole test set through the accelerator and compare with the QONNX/software accuracy (episodes 9 and 14).
- **Latency:** time one input, many times, and report the median.
- **Throughput:** a batch of 1,000 or more, with the batch size stated (FINN's `throughput_test` does this).
- **Resources:** from the post-place-and-route report, not the estimates.
- **Energy:** a USB power meter on the supply (PYNQ-Z2) or a meter on the 12 V input (KV260): measure idle power, then power while running, and divide the extra by the throughput.

## 6. What to build next

Beginner:
- Integer input: feed 8-bit integer pixels and remove the input thresholds.
- Bit sweep: 1, 2 and 3 bits with Brevitas (episode 8).
- hls4ml with per-layer precision and rounding (episode 11).

Intermediate:
- FINN vs hls4ml on the same network and board.
- Keyword spotting: a small audio network.
- Anomaly detection on sensor data, with low latency.

Advanced, on the KV260: camera frame → resize and normalise in the PL → a quantized CNN (DPU or FINN) → result on the ARM → measure frame-to-answer latency.

## 7. Make it reproducible

Publish your code and exact tool versions, your setup (board, clock, batch, threads), and the raw data from every run, not just the best one.

What this series did not measure: our own board runs (there were none). Every board number shown was published by AMD's open source projects and labelled. Your runs are the numbers that matter.

## Recap

- Five metrics, from accuracy to energy.
- Warm up, repeat, report the median and spread.
- Batch size changes everything (28 times here).
- Ask what is inside the timer, and compare on what you need.
