<?php

declare(strict_types=1);

/*
 * Summarizes one raw xhprof profile written by xhprof-prepend.php: the functions that cost the most wall time, with
 * their call count, inclusive and exclusive wall time, and inclusive CPU time. Exclusive time is what a function spent
 * in its own code, not in the functions it called: the place to look first.
 *
 *   php .ai/skills/testing-best-practices/scripts/xhprof-top.php <profile.json> [--top=30] [--sort=excl|incl]
 *       [--match=<substring>]
 *
 * --match keeps only the functions whose name contains the substring, e.g. --match='App\' for project code.
 */

function fail(string $message): never
{
    fwrite(STDERR, "xhprof-top: {$message}\n");

    exit(1);
}

$arguments = array_slice($argv, 1);
$path = null;
$top = 30;
$sort = 'excl';
$match = null;

foreach ($arguments as $argument) {
    if (preg_match('/^--top=([1-9][0-9]*)$/', $argument, $found) === 1) {
        $top = (int) $found[1];
    } elseif (preg_match('/^--sort=(excl|incl)$/', $argument, $found) === 1) {
        $sort = $found[1];
    } elseif (preg_match('/^--match=(.+)$/', $argument, $found) === 1) {
        $match = $found[1];
    } elseif (! str_starts_with($argument, '--') && $path === null) {
        $path = $argument;
    } else {
        fail("Unknown or malformed argument: {$argument}. Usage: <profile.json> [--top=N] [--sort=excl|incl] [--match=TEXT].");
    }
}

if ($path === null) {
    fail('Name the profile file, e.g. /tmp/xhprof-run/1234-pest.json.');
}

$json = @file_get_contents($path);

if ($json === false) {
    fail("Cannot read {$path}.");
}

try {
    $edges = json_decode($json, true, flags: JSON_THROW_ON_ERROR);
} catch (JsonException $exception) {
    fail("{$path} is not valid JSON: " . $exception->getMessage());
}

if (! is_array($edges) || $edges === []) {
    fail("{$path} holds no xhprof data.");
}

/** @var array<string, array{calls: int, incl: int, cpu: int, children: int}> $functions */
$functions = [];

// xhprof keys each caller-callee pair "parent==>child" (the root is "main()"), with call count ct, wall time wt and
// CPU time cpu in microseconds. A function's inclusive time is the sum over the pairs it is the callee of; its
// exclusive time takes away the inclusive time of the pairs it is the caller of.
foreach ($edges as $pair => $metrics) {
    if (! is_array($metrics) || ! is_int($metrics['ct'] ?? null) || ! is_int($metrics['wt'] ?? null) || ! is_int($metrics['cpu'] ?? null)) {
        fail("Pair {$pair} lacks ct, wt, or cpu; was the profile taken with XHPROF_FLAGS_CPU?");
    }

    $parts = explode('==>', (string) $pair);
    $child = $parts[1] ?? $parts[0];
    $functions[$child] ??= ['calls' => 0, 'incl' => 0, 'cpu' => 0, 'children' => 0];
    $functions[$child]['calls'] += $metrics['ct'];
    $functions[$child]['incl'] += $metrics['wt'];
    $functions[$child]['cpu'] += $metrics['cpu'];

    if (isset($parts[1])) {
        $functions[$parts[0]] ??= ['calls' => 0, 'incl' => 0, 'cpu' => 0, 'children' => 0];
        $functions[$parts[0]]['children'] += $metrics['wt'];
    }
}

$total = $functions['main()']['incl'] ?? fail("{$path} has no main() entry.");
$rows = [];

foreach ($functions as $name => $function) {
    if ($match !== null && ! str_contains($name, $match)) {
        continue;
    }

    $rows[] = [$name, $function['calls'], $function['incl'], $function['incl'] - $function['children'], $function['cpu']];
}

usort($rows, static fn (array $a, array $b): int => $sort === 'excl' ? $b[3] <=> $a[3] : $b[2] <=> $a[2]);

printf("Total wall %.1f ms. Sorted by %s wall time.%s\n", $total / 1000, $sort === 'excl' ? 'exclusive' : 'inclusive', $match === null ? '' : " Only names containing '{$match}'.");
printf("%10s %10s %10s %6s %10s  %s\n", 'calls', 'incl ms', 'excl ms', 'excl %', 'cpu ms', 'function');

foreach (array_slice($rows, 0, $top) as [$name, $calls, $incl, $excl, $cpu]) {
    printf("%10d %10.1f %10.1f %6.1f %10.1f  %s\n", $calls, $incl / 1000, $excl / 1000, 100 * $excl / $total, $cpu / 1000, $name);
}
