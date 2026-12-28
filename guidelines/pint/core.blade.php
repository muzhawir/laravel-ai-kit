@if (\Composer\InstalledVersions::isInstalled('tightenco/duster'))
# Laravel Pint

Replaces Boost's Pint rules, which run `vendor/bin/pint` alone and skip Duster's other tools (FMT1). For a project that formats with
Duster, Pint runs only inside it: never run `vendor/bin/pint` directly, and format PHP as FMT3 says.
@elseif (\Composer\InstalledVersions::isInstalled('laravel/pint'))
# Laravel Pint

Replaces Boost's Pint rules, whose `--dirty` also rewrites uncommitted files that are not yours (SAF5). After editing PHP and before
handing work back, format exactly the files you changed (WRK3): `vendor/bin/pint app/Foo.php app/Bar.php`.
@endif
