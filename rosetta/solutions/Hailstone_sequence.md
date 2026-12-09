<!-- task: Hailstone sequence -->
<!-- engine: fast -->
The search below 100,000 takes more than the reference interpreter's default limit of 50 million steps, so this is run with <code>trawl fast</code>, which compiles the same program to C (under a second). The interpreter prints the same thing in about a minute with a higher limit: <code>trawl run Hailstone_sequence.trawl --max-steps 250000000</code>.
