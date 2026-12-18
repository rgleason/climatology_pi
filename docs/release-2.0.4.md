# Climatology 2.0.4 candidate

This includes Paul OBrien's previously unmerged [cyclone correction](https://github.com/rgleason/climatology_pi/pull/96). The 2.0.3 note records that proposal. Rick's starting master was 2.0.2.

A route query reads a stable snapshot of the filtered historical storm tracks. A change to the filters publishes a new snapshot. Readers already in progress can finish with the old one. The callback no longer needs a pointer to the chart overlay object while that object is being closed. A missing index reports unavailable. An empty filtered index reports no crossing.

For review, check a crossing, separated parallel routes, a route over the date line and a winter date range spanning New Year. Change the storm filters while a routing report is open, then close and reopen Climatology. The automatic tests exercise the index and publication of snapshots. The host interaction still needs manual verification.

The build uses the TP release workflow and the existing 2026.2 data, with native Windows qualification before staging. Review the two tp-* files in the repository root for build exceptions.
