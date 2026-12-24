# Two experiments, one machine

Measurements on the Windows 11 reference PC, i5-12400F, RX 7600, 16 GB, driver 32.0.32029.2010. Release builds with the Phase 8 sources in this checkout. See the [raw records](results). The desktop was in use. No Roblox session, second computer or hosted service was available. No cross-platform winner can be inferred.

## Regatta · controlled rendering

Run after preparing games and building the preview executables. Use a fresh project and result directory.

    python make.py ../build/cargo/release/kit.exe ../build/Regatta --compare
    python compare/measure.py ../build/cargo/release/render.exe ../build/Regatta ../build/measurements

The authored level has a 400 × 250 grid of 0.92 × 0.5 × 0.92 blocks at integer spacing centred on the origin. No collisions. Sixteen 2 × 2 × 2 markers run a triangular path with a 480-tick period and 15-tick phase offsets. One metre per coordinate unit. The fixed camera at (0,44,124) looks at (0,0,-12) with one radian vertical FOV. A fixed camera isolates moving rows. Use a 1920 × 1080 viewport, default Rubrix DX12 detail, no audio, one tick per frame. The 16 markers are synthetic objects. There are no network players in this experiment.

For the comparison, use [Control.client.luau](Control.client.luau) as a LocalScript in StarterPlayerScripts in a new empty local place without spawn, baseplate or character. Set Players.CharacterAutoLoads false on the server. Disable streaming, select the same GPU, resolution, quality and fastest available frame cap. Record client version, actual viewport, frame cap, rendering API, graphics quality, shadows, visible objects and editor overhead. Repeat at least five times. Preserve every indexed Intervals block, then call `measure.summary` on the concatenated 1,800 values. Collect separate [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) dumps and memory counters. PreRender cadence, Studio overhead, automatic LOD, lighting, GPU queuing and presentation can differ from Rubrix offscreen submission. Do not compare a frame cap with uncapped throughput, or construction time with process startup. This Luau workload is unexecuted.

Each Rubrix run renders 2,041 frames, discards the first 240 intervals and retains 1,800. Mean FPS is 1,000 divided by mean interval in ms. The 1% low uses the mean of the slowest 18 intervals. Frame p99 is nearest rank within a run. Engine CPU/GPU timings cover the entire run and GPU counters include separate passes. The table gives medians of five run statistics for the uncapped row. The sixth run uses 8 ms pacing for clock and memory checks. No p99 is calculated over five runs.

| Mode | Mean FPS | 1% low | Interval p50 / p99 | CPU p50 | GPU p50 |
|---|---:|---:|---:|---:|---:|
| Uncapped offscreen | 501.45 | 416.78 | 1.98 / 2.31 ms | 0.337 ms | 1.958 ms |
| Paced offscreen, one run | 120.52 | 106.51 | 8.29 / 9.12 ms | 0.529 ms | 3.334 ms |
| Roblox | untested | untested | untested | untested | untested |

59,508 of 100,016 objects drawn in the last main pass. First picture 604 ms with an empty local runtime folder, then 463–532 ms in the other uncapped runs. No driver cache reset. The paced run lasted over eight seconds and reported 232.9 MB private and 130.1 MB on the GPU. Windows can include GPU memory in private bytes. Do not add them. These are offscreen pipeline intervals, not a display refresh rate or a Tideball FPS claim.

## Tideball · multiplayer

Run `python compare/rooms.py PATH_TO_KIT PATH_TO_TIDEBALL NEW_RESULTS`. The two profiles alternate in three pairs. Each uses 16 separate simulated clients, 900 ticks at 60 Hz, seed 1, real loopback QUIC, either direct or a proxy with 100 ms round trip, 0 jitter and 2% loss. Scenes have 100,000 static visuals, 17 static colliders, three moving balls, and 16 articulated player rows. The SDK game does not add a synthetic collision for each visual. The proxy models packet loss, not independent hosts.

| Profile | Room tick p50 by run (ms) | Room tick p99 by run (ms) | Peak replay | Largest client correction p99 |
|---|---|---|---:|---:|
| Direct | 1.029, 0.940, 0.850 | 3.481, 3.259, 3.548 | 15.62 ms | 0.353 m |
| Impaired | 0.492, 0.324, 0.412 | 1.194, 1.549, 3.166 | 12.92 ms | 0.510 m |

All rooms finished with 16 live clients and no restarts. Peak restricted room residency 10.64 MB. Direct session counters peaked at 83.6 kbit/s per player. Impaired simulated wire traffic averaged 88.88 kbit/s across 48 client runs, maximum 91.28. Proxy and direct counters have different scopes. Replay exceeded the 4 ms target. Input schedules and packet arrival change the physics workload. Lower impaired tick cost is not evidence that delay improves performance. Clients reported gaps. No reconnect was induced in these runs.

[Separate invitation rehearsal](results/joins.json) used one host and two guests. One cold visit fetched 6,736,930 bytes of a 6,737,472-byte package, a repeat fetched no bodies. The 542-byte signed manifest and small offer are separate. The timing before play excludes the first replicated tick. No human input or physical network latency was measured. Reproduce with [the rehearsal](../rehearse.py). The review key is temporary. Compare package contents, not signer IDs.
