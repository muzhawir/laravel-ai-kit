<?php

declare(strict_types=1);

/*
 * Reads the per-test durations and the coverage edges Pest's test impact analysis (Tia) keeps in
 * storage/framework/tia/graph.json and prints where the suite spends its time: the slowest files and tests, the
 * estimated wall time of a parallel run, the hub files nearly every test file executes, and what a change to a given
 * file would rerun. It loads nothing but PHP itself and writes nothing.
 *
 * Run from the project root, in the web container:
 *   php .ai/skills/testing-best-practices/scripts/tia-profile.php [--top=20] [--workers=16] [--hub-share=0.9]
 *       [--branch=<name>] [--reach=<path> ...]
 *
 * The durations are those of each test's last real run, under whatever load that run had: a parallel run records
 * slower times than a sequential one, and a replayed test keeps the time of the run that executed it.
 */

const GRAPH_PATH = 'storage/framework/tia/graph.json';
const SUPPORTED_SCHEMA = 2;

/**
 * @param  list<string>  $argv
 * @return array{top: int, workers: int, hubShare: float, branch: string|null, reach: list<string>}
 */
function parseOptions(array $argv): array
{
    $known = ['top', 'workers', 'hub-share', 'branch', 'reach'];

    foreach (array_slice($argv, 1) as $argument) {
        if (preg_match('/^--([a-z-]+)=(.*)$/', $argument, $match) !== 1 || ! in_array($match[1], $known, true) || $match[2] === '') {
            fail("Unknown or malformed argument: {$argument}. Known: --top=N, --workers=N, --hub-share=F, --branch=NAME, --reach=PATH.");
        }
    }

    $options = getopt('', ['top:', 'workers:', 'hub-share:', 'branch:', 'reach:']);

    if ($options === false) {
        fail('Could not read the arguments.');
    }

    foreach (['top', 'workers', 'hub-share', 'branch'] as $single) {
        if (is_array($options[$single] ?? null)) {
            fail("--{$single} may be given once.");
        }
    }

    $reach = $options['reach'] ?? [];

    return [
        'top' => positiveInt($options['top'] ?? '20', 'top'),
        'workers' => positiveInt($options['workers'] ?? '16', 'workers'),
        'hubShare' => share($options['hub-share'] ?? '0.9'),
        'branch' => isset($options['branch']) ? (string) $options['branch'] : null,
        'reach' => array_values(array_map(strval(...), is_array($reach) ? $reach : [$reach])),
    ];
}

function positiveInt(mixed $value, string $name): int
{
    if (! is_string($value) || preg_match('/^[1-9][0-9]*$/', $value) !== 1) {
        fail("--{$name} must be a whole number of at least 1, got " . var_export($value, true) . '.');
    }

    return (int) $value;
}

function share(mixed $value): float
{
    if (! is_string($value) || ! is_numeric($value) || (float) $value <= 0.0 || (float) $value > 1.0) {
        fail('--hub-share must be a number above 0 and at most 1, got ' . var_export($value, true) . '.');
    }

    return (float) $value;
}

function fail(string $message): never
{
    fwrite(STDERR, "tia-profile: {$message}\n");

    exit(1);
}

function currentBranch(): string
{
    $head = @file_get_contents('.git/HEAD');

    if ($head === false) {
        fail('Cannot read .git/HEAD; run from the project root or pass --branch=NAME.');
    }

    if (preg_match('#^ref: refs/heads/(.+)$#', trim($head), $match) !== 1) {
        fail('HEAD is detached (' . trim($head) . '); pass --branch=NAME.');
    }

    return $match[1];
}

/**
 * @return array<string, mixed>
 */
function readGraph(): array
{
    $json = @file_get_contents(GRAPH_PATH);

    if ($json === false) {
        fail('Cannot read ' . GRAPH_PATH . '; run the suite once under Tia first.');
    }

    try {
        $graph = json_decode($json, true, flags: JSON_THROW_ON_ERROR);
    } catch (JsonException $exception) {
        fail(GRAPH_PATH . ' is not valid JSON: ' . $exception->getMessage());
    }

    if (! is_array($graph) || ($graph['schema'] ?? null) !== SUPPORTED_SCHEMA) {
        fail(GRAPH_PATH . ' has schema ' . var_export(is_array($graph) ? ($graph['schema'] ?? null) : null, true) . '; this script reads schema ' . SUPPORTED_SCHEMA . '.');
    }

    foreach (['files', 'edges', 'baselines'] as $key) {
        if (! is_array($graph[$key] ?? null)) {
            fail(GRAPH_PATH . " has no '{$key}' map.");
        }
    }

    return $graph;
}

/**
 * @param  array<string, mixed>  $results
 * @return array{byFile: array<string, array{seconds: float, tests: int}>, times: list<float>, tests: array<string, float>, withoutFile: int}
 */
function collectTimes(array $results): array
{
    $byFile = [];
    $times = [];
    $tests = [];
    $withoutFile = 0;

    foreach ($results as $id => $result) {
        if (! is_array($result) || ! is_int($result['time'] ?? null) && ! is_float($result['time'] ?? null)) {
            fail("Result {$id} has no numeric time.");
        }

        $seconds = (float) $result['time'];
        $times[] = $seconds;
        $tests[(string) $id] = $seconds;

        if (! isset($result['file']) || ! is_string($result['file'])) {
            $withoutFile++;

            continue;
        }

        $byFile[$result['file']] ??= ['seconds' => 0.0, 'tests' => 0];
        $byFile[$result['file']]['seconds'] += $seconds;
        $byFile[$result['file']]['tests']++;
    }

    sort($times);

    return ['byFile' => $byFile, 'times' => $times, 'tests' => $tests, 'withoutFile' => $withoutFile];
}

/**
 * Longest-processing-time assignment: each test file runs whole on one worker, the biggest first, each on the worker
 * with the least load so far.
 *
 * @param  list<float>  $fileSeconds
 */
function estimatedWall(array $fileSeconds, int $workers): float
{
    rsort($fileSeconds);
    $loads = array_fill(0, $workers, 0.0);

    foreach ($fileSeconds as $seconds) {
        $lightest = array_keys($loads, min($loads), true)[0];
        $loads[$lightest] += $seconds;
    }

    return max($loads);
}

/**
 * @param  list<float>  $sorted
 */
function quantile(array $sorted, float $q): float
{
    if ($sorted === []) {
        fail('The baseline holds no results.');
    }

    return $sorted[(int) floor($q * count($sorted))];
}

/**
 * @param  array<string, list<int>>  $edges
 * @return array<int, int> file index => number of test files whose edges hold it
 */
function reachCounts(array $edges): array
{
    $counts = [];

    foreach ($edges as $sources) {
        foreach (array_unique($sources) as $index) {
            $counts[$index] = ($counts[$index] ?? 0) + 1;
        }
    }

    return $counts;
}

function seconds(float $value): string
{
    return number_format($value, 1, '.', '');
}

$options = parseOptions($argv);
$graph = readGraph();
$branch = $options['branch'] ?? currentBranch();

if (! is_array($graph['baselines'][$branch] ?? null)) {
    fail("No baseline for branch '{$branch}'. Baselines: " . implode(', ', array_keys($graph['baselines'])) . '.');
}

$baseline = $graph['baselines'][$branch];

if (! is_array($baseline['results'] ?? null)) {
    fail("The baseline of '{$branch}' has no results.");
}

/** @var list<string> $files */
$files = array_values($graph['files']);
/** @var array<string, list<int>> $edges */
$edges = $graph['edges'];
$collected = collectTimes($baseline['results']);
$byFile = $collected['byFile'];
$total = array_sum($collected['times']);
$fileSeconds = array_map(static fn (array $file): float => $file['seconds'], $byFile);
arsort($fileSeconds);
$longestFile = array_key_first($fileSeconds);

if ($longestFile === null) {
    fail("The baseline of '{$branch}' holds no result with a test file.");
}

$out = [];
$out[] = sprintf('Tia profile: cabang %s, commit %s, %d hasil dari %d berkas tes (%d tanpa berkas)', $branch, substr((string) ($baseline['sha'] ?? '?'), 0, 7), count($collected['times']), count($byFile), $collected['withoutFile']);
$out[] = sprintf('CPU total: %s s (%s menit); median per tes %s s; p90 per tes %s s', seconds($total), seconds($total / 60), number_format(quantile($collected['times'], 0.5), 3, '.', ''), number_format(quantile($collected['times'], 0.9), 3, '.', ''));
$out[] = sprintf('Perkiraan waktu dinding %d worker: %s s; berkas terlama %s %s s', $options['workers'], seconds(estimatedWall(array_values($fileSeconds), $options['workers'])), $longestFile, seconds($fileSeconds[$longestFile]));
$out[] = '';
$out[] = 'Berkas terlambat (total s, tes, rata-rata s):';

foreach (array_slice($fileSeconds, 0, $options['top'], true) as $file => $fileTotal) {
    $out[] = sprintf('%s %d %s %s', seconds($fileTotal), $byFile[$file]['tests'], number_format($fileTotal / $byFile[$file]['tests'], 2, '.', ''), $file);
}

$tests = $collected['tests'];
arsort($tests);
$out[] = '';
$out[] = 'Tes terlambat (s):';

foreach (array_slice($tests, 0, $options['top'], true) as $id => $testSeconds) {
    $out[] = sprintf('%s %s', seconds($testSeconds), mb_substr((string) $id, 0, 160));
}

$reach = reachCounts($edges);
$threshold = (int) ceil($options['hubShare'] * count($edges));
$hubs = [];

foreach ($reach as $index => $count) {
    if ($count >= $threshold) {
        $hubs[$files[$index] ?? fail("Edge index {$index} names no file.")] = $count;
    }
}

ksort($hubs);
$out[] = '';
$out[] = sprintf('Berkas pusat (dijangkau >= %s%% dari %d berkas tes): %d', rtrim(rtrim(number_format($options['hubShare'] * 100, 1, '.', ''), '0'), '.'), count($edges), count($hubs));

foreach ($hubs as $file => $count) {
    $out[] = sprintf('%d %s', $count, $file);
}

if ($options['reach'] !== []) {
    $out[] = '';
}

foreach ($options['reach'] as $path) {
    $index = array_search($path, $files, true);

    if ($index === false) {
        fail("{$path} tidak ada di graph Tia.");
    }

    $reaching = array_keys(array_filter($edges, static fn (array $sources): bool => in_array($index, $sources, true)));
    // A test file can hold edges but no result in this baseline (e.g. one deleted since): it is counted, not timed.
    $timed = array_values(array_filter($reaching, static fn (string $testFile): bool => isset($byFile[$testFile])));
    $reachingSeconds = array_map(static fn (string $testFile): float => $byFile[$testFile]['seconds'], $timed);
    $out[] = sprintf('Jangkauan %s: %d berkas tes (%d tanpa hasil), %s s CPU, perkiraan dinding %d worker %s s', $path, count($reaching), count($reaching) - count($timed), seconds(array_sum($reachingSeconds)), $options['workers'], seconds($reachingSeconds === [] ? 0.0 : estimatedWall($reachingSeconds, $options['workers'])));
}

echo implode("\n", $out), "\n";
