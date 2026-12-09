<!-- task: Twin primes -->
<!-- engine: fast -->
The count is one <code>sweep</code>, which runs <code>twin?</code> on every p in a range and counts the yeses. Run with <code>trawl fast</code>, the same program compiled to C. On a multi-core machine, <code>trawl fast twin.trawl --jobs 0</code> shares the sweep across every core and prints the same output.
