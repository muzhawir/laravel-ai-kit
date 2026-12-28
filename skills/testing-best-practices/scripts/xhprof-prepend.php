<?php

declare(strict_types=1);

/*
 * Loaded through auto_prepend_file by the xhprof recipe in rules/performance.md: profiles the whole PHP process and,
 * when it ends, writes the raw xhprof data to $XHPROF_OUT/<pid>-<script>.json. `artisan test` starts Pest in a child
 * process, so both processes write a file; the Pest one is named after vendor/bin/pest.
 */

$outputDirectory = getenv('XHPROF_OUT');

if ($outputDirectory === false || $outputDirectory === '') {
    fwrite(STDERR, "xhprof-prepend: XHPROF_OUT is not set; set it to the directory the profiles go to.\n");

    exit(1);
}

if (! function_exists('xhprof_enable')) {
    fwrite(STDERR, "xhprof-prepend: the xhprof extension is not loaded in this process.\n");

    exit(1);
}

xhprof_enable(XHPROF_FLAGS_CPU | XHPROF_FLAGS_MEMORY);

register_shutdown_function(static function () use ($outputDirectory): void {
    $script = basename((string) ($_SERVER['argv'][0] ?? 'php'));
    $path = rtrim($outputDirectory, '/') . '/' . getmypid() . '-' . $script . '.json';

    if (file_put_contents($path, json_encode(xhprof_disable(), JSON_THROW_ON_ERROR)) === false) {
        fwrite(STDERR, "xhprof-prepend: cannot write {$path}.\n");
    }
});
