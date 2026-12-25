# Turns, a load guard and host health (2026-12-25)

- A guard that lets no more machines wake up while the host is at full load. An admin
  switches it on at /admin/capacity, without a restart. Off to begin with.
- On its way, still locked: turns of 60 minutes at a machine with a line behind them,
  switched on in the same place.
- Live now for admins at /admin/capacity: the page shows how long work waits for the CPU, the disks and memory, for the
  last 6, 12, 24 or 48 hours.
- Visitors notice nothing until a switch is on.
