# Laravel Pint

Replaces Boost's Pint rules, which run `vendor/bin/pint` alone and skip Duster's other tools (FMT1). For a project that formats with
Duster, Pint runs only inside it: never run `vendor/bin/pint` directly, and format PHP as FMT3 says.
