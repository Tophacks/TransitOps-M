# Engineering backlog

Updated 2026-10-25. Current simulation is an uncalibrated state-machine prototype.

## Completed
- Station-boundary/dwell correction and faulted-dwell freeze (2026-10-24).
- Explicit guarded resume and empty-battery release rejection (2026-10-25).
- Six executable single-bus Python/browser parity fixtures (2026-10-25).

## Next delivery
1. Route occupancy and separation: prevent release into an occupied entry,
   hold behind a stopped leader, cover the wrap boundary and deterministic
   command order. Define conservative normalized clearance assumptions first;
   do not label them physical safety distances.
2. Share route geometry between movement and display and draw all registered
   buses. Replace instant mock depot arrival with forward depot travel and
   reservation/arrival state transitions.
3. Explicit time/distance units and configurable motion assumptions, then a
   deterministic experiment runner with complete logs and run metadata.
4. Compare policies using trips, dwell, blocked entries and recovery time.
   Passenger waiting needs a passenger model before it can be reported.

## Deferred physical work
Select one guided HO bus, verify Canadian charger/input compatibility and loop
clearance, then measure tracking/stopping before designing one instrumented bay.
Current two-bay CAD remains a separate concept and is not fabrication-ready.
