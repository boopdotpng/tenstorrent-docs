# Issuing and waiting

NoC and DRAM / NoC. HTML: https://boopdotpng.github.io/tenstorrent-docs/isa/noc-issue.html

~27 cycles per write command · ~29 cycles per read command · status read ~2 cycles

Program a command buffer, write `NOC_CMD_CTRL`, and wait on the per-TID counters. A buffer is free to reuse when the counter that matches its direction reaches zero.

## Issue one request

```python
NIU = 0xFFB20000 + noc * 0x10000
CB  = NIU + buf * 0x800                       # buf 0..3
OUTSTANDING = lambda tid: NIU + 0x240 + 4*tid # NIU_MST_REQS_OUTSTANDING_ID: reads + write acks not yet back
OUTGOING    = lambda tid: NIU + 0x280 + 4*tid # NIU_MST_WRITE_REQS_OUTGOING_ID: write data not yet out of L1

# once per launch: fields that never change
CB.NOC_CTRL = RESP_MARKED | VC_STATIC | (1 << 13) | (WRITE if is_write else 0)   # static VC 1
CB.NOC_PACKET_TAG = tid << 10

# per request
while CB.NOC_CMD_CTRL: pass                   # the initiator is still busy with the previous request
if is_write:
  CB.NOC_TARG_ADDR_LO = local_l1              # the source is local
  CB.NOC_RET_ADDR_LO, CB.NOC_RET_ADDR_MID, CB.NOC_RET_ADDR_HI = remote_lo, remote_hi, coord   # y << 6 | x
else:
  CB.NOC_TARG_ADDR_LO, CB.NOC_TARG_ADDR_MID, CB.NOC_TARG_ADDR_HI = remote_lo, remote_hi, coord
  CB.NOC_RET_ADDR_LO = local_l1
CB.NOC_AT_LEN_BE = nbytes                     # <= 16 KiB unless relying on hardware splitting
fence(); CB.NOC_CMD_CTRL = 1; fence()
```

## Wait

```python
def wait(tid, acked):
  while CB_read.NOC_CMD_CTRL or CB_write.NOC_CMD_CTRL: pass  # every request on this TID has been initiated
  while read32(OUTGOING(tid)): pass       # write data has left L1: the source buffer can be reused
  if acked:
    while read32(OUTSTANDING(tid)): pass  # reads landed / non-posted writes acknowledged
  fence()
```

## Posted vs non-posted, latency to completion

NoC 0, 1 hop, 4..64 B, cycles after issue [probed]:

| mode | sender done | receiver sees data | completion signal |
|---|---|---|---|
| posted write | 97..105 | 87..114 | none at the sender: OUTGOING only says the data left L1 |
| non-posted write | 248..253 | 87..102 | OUTSTANDING returns to 0 when the ack arrives |
| read | 240..248 | — | OUTSTANDING |
| atomic increment | 250 | 81..85 | OUTSTANDING (atomic response) |

Posted and non-posted DRAM writes ran at the same bandwidth, 474.6 vs 474.7 GB/s at 117 workers [probed]. Non-posted acks travel on the response VCs (vc 6/7 flit counters at the receiver). Posted writes remove that return traffic.

## Issue cost

| measurement | cycles | source loop |
|---|---|---|
| back-to-back write commands, 16..1024 B, then drain | 27.1 / cmd | microbench, both NoCs [probed] |
| back-to-back read commands, 16..64 B | 29.1 / cmd | microbench, both NoCs [probed] |
| BRISC command issue in a ttrv kernel loop | 41..59 / cmd | ttrv codegen |
| atomic increments from one initiator | 36.1 / op | microbench |
| load of a NIU status register (same address, any RISC, alone or all 5 at once) | ~2.0 / load | microbench [probed] |

## Rules

| do | why |
|---|---|
| Give each RISC its own command buffer *and* TID on a shared NIU. | Two RISCs sharing one command buffer and TID corrupted commands and hung the card (see below). |
| Poll `NOC_CMD_CTRL` == 0 before writing any field of that command buffer. | Fields written while it is busy change the request still being initiated. |
| Wait on OUTGOING before reusing a write source buffer. Wait on OUTSTANDING before reading read data or relying on a non-posted write. | A request has only been issued, not completed, when `NOC_CMD_CTRL` clears. |
| Keep fewer than 256 requests in flight per TID. | The counters are 8 bits (tt-isa-documentation BlackholeA0/NoC/Counters.md). A wrapped counter reads 0 early. |
| Do not combine multicast with `RESP_MARKED` on a TID you wait on to reach 0. | Each receiver acks, so the counter does not balance (Counters.md, "Broadcast write requests"). |
| Set `VC_STATIC` (any VC) on DRAM write streams. | Dynamic VC halved write bandwidth: 243 vs 473..476 GB/s ([DRAM throughput](https://boopdotpng.github.io/tenstorrent-docs/isa/dram-throughput.md)). |

> **Caution:** BRISC and NCRISC of one tile using the same NIU, command buffer and TID corrupted the commands and hung the card. It needed `tt-smi -r`. Fixed by giving each RISC command buffer `1 + slot` and TID `1 + slot`.

> **Warning:** If you enable the NIU request FIFOs (`NIU_CFG_0` bit 16), a `NOC_CMD_CTRL` write to a full FIFO is silently dropped, and the counters skip queued requests. Read tt-isa-documentation BlackholeA0/NoC/MemoryMap.md "NIU Request FIFOs" first. blackhole-py leaves the FIFOs off.

Source: boop-docs/archive/microbenching/docs/noc/ (noc-dependency-latency.md, noc-packet-latency-pipelined.md, noc-counter-probe.md, noc-atomic-calibration.md); boop-docs/timing/evidence/historical/riscv-contention-microbench.md; boop-docs/measurements/dram-traffic-patterns.md §2 E3, §5.1; blackhole-py-archive/research.md (41..59 cyc/cmd); blackhole-py tinybh/fw/noc.c.
