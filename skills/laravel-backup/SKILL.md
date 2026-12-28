---
name: laravel-backup
description: "Configure and extend spatie/laravel-backup for database and file backups, cleanup strategies, health monitoring, and notifications. Activates when working with backup configuration, scheduling backups, creating custom cleanup strategies or health checks, customizing notifications, or when the user mentions backups, backup monitoring, backup cleanup, or spatie/laravel-backup."
license: MIT
metadata:
  author: spatie
---

> Project fork of the Laravel Boost skill, aligned with the project's Engineering Principles (`.ai/guidelines/engineering-principles/guidelines.md`); where the two differ, the principles win.

# Laravel Backup

## When to Apply

Activate this skill when:

- Configuring backup sources, destinations, or notifications
- Scheduling backup, cleanup, or monitor commands
- Creating custom cleanup strategies or health checks
- Customizing backup notifications
- Troubleshooting backup failures

## Key Commands

Commands are written bare (`php artisan`): run them where the project's environment rules say.

Only `backup:list` reads. The others are guarded actions (SAF1, SAF2):

- `backup:run` writes archives to every configured destination disk, remote ones included.
- `backup:clean` deletes backups from those disks.
- `backup:run`, `backup:clean`, and `backup:monitor` can each send notifications to real recipients.

Run none of them unless the user asks for that command on that target in this conversation. An approval covers that command and target once. Before you ask, read which disks and notification channels the configuration resolves to, and state them (SAF4). `--disable-notifications` on `backup:run` and `backup:clean` stops the notifications, not the write or the delete.

```bash
# Run a backup
php artisan backup:run

# Backup only the database
php artisan backup:run --only-db

# Backup specific database connections
php artisan backup:run --db-name=mysql --db-name=pgsql

# Backup only files (no database)
php artisan backup:run --only-files

# Backup to a specific disk (writes to that disk: name the disk when you ask)
php artisan backup:run --only-to-disk=s3

# Custom filename
php artisan backup:run --filename=my-backup.zip

# Clean old backups (deletes backups)
php artisan backup:clean

# List all backups (read-only)
php artisan backup:list

# Monitor backup health (can send notifications)
php artisan backup:monitor

# Use an alternative config key
php artisan backup:run --config=backup_secondary
```

## Scheduling

A schedule entry runs these guarded commands later, without anyone asking again (SAF1). Add or change one only when the user asks for it, and only after the destination, its encryption, and the retention are decided (see Configuration).

Add to `routes/console.php`:

```php
use Illuminate\Support\Facades\Schedule;

Schedule::command('backup:clean')->daily()->at('01:00');
Schedule::command('backup:run')->daily()->at('01:30');
Schedule::command('backup:monitor')->daily()->at('10:00');
```

## Configuration

Published to `config/backup.php` with sections: `backup` (source files/databases, destination disks, encryption), `notifications` (mail, Slack, Discord), `monitor_backups` (health checks), and `cleanup` (retention strategy).

### Database Dump Customization

Customize dumps per connection in `config/database.php`:

```php
'mysql' => [
    // ...
    'dump' => [
        'exclude_tables' => ['telescope_entries', 'telescope_monitoring'],
        'useSingleTransaction' => true,
    ],
],
```

Enable dump compression:

```php
// config/backup.php
'database_dump_compressor' => \Spatie\DbDumper\Compressors\GzipCompressor::class,
```

### Multiple Backup Destinations

A backup holds the personal data of the database it dumps. Where backups are stored, who can read that storage, and how long they are kept are the user's decisions (SEC4, EVD6): propose the options, and add or change no destination or retention setting before the user decides.

```php
// config/backup.php
'destination' => [
    'disks' => ['local', 's3'],
],
```

Every destination must be encrypted (SEC4). Set the archive password below for every backup. For a remote disk such as `s3`, also require server-side encryption on the disk or bucket, and confirm with the user that it is on. A disk needs its driver package installed: adding one is a dependency change the user approves (DSG5).

### Encryption

Encryption is required here, not optional.

```php
// config/backup.php
'password' => env('BACKUP_ARCHIVE_PASSWORD'),
'encryption' => 'default', // Uses ZipArchive::EM_AES_256
```

An empty or missing `BACKUP_ARCHIVE_PASSWORD` disables encryption without an error, and the archive is then written in clear. Confirm that the variable is set in the environment before a backup runs or is scheduled. Keep the password out of code, commits, logs, and your output (SEC4).

## Custom Cleanup Strategy

Extend `Spatie\Backup\Tasks\Cleanup\CleanupStrategy` and implement `deleteOldBackups`. A strategy must always keep the newest backup, whatever its age, as the default strategy does (SAF4): when backups stop running, an age rule alone deletes the last one. Which backups a strategy keeps is the user's decision (EVD6).

```php
<?php

declare(strict_types=1);

namespace App\Backup;

use Spatie\Backup\BackupDestination\Backup;
use Spatie\Backup\BackupDestination\BackupCollection;
use Spatie\Backup\Tasks\Cleanup\CleanupStrategy;

class MyCleanupStrategy extends CleanupStrategy
{
    public function deleteOldBackups(BackupCollection $backups): void
    {
        // The newest backup is never deleted, even when it is older than the limit.
        $newestBackup = $backups->newest();

        $backups
            ->reject(fn (Backup $backup): bool => $backup === $newestBackup
                || $backup->date()->gt(now()->subMonth()))
            ->each(function (Backup $backup): void {
                $backup->delete();
            });
    }
}
```

Ship the strategy with tests that fail without each rule: the newest backup survives when every backup is older than the limit, a backup inside the limit survives, and an older one that is not the newest is deleted (VER9).

Register in `config/backup.php`:

```php
'cleanup' => [
    'strategy' => \App\Backup\MyCleanupStrategy::class,
],
```

## Custom Health Check

Extend `Spatie\Backup\Tasks\Monitor\HealthCheck` and implement `checkHealth`:

```php
<?php

declare(strict_types=1);

namespace App\Backup;

use Spatie\Backup\BackupDestination\BackupDestination;
use Spatie\Backup\Tasks\Monitor\HealthCheck;

class MinimumBackupCount extends HealthCheck
{
    protected int $minimumCount;

    public function __construct(int $minimumCount = 3)
    {
        $this->minimumCount = $minimumCount;
    }

    public function checkHealth(BackupDestination $backupDestination): void
    {
        $this->failIf(
            $backupDestination->backups()->count() < $this->minimumCount,
            "Expected at least {$this->minimumCount} backups."
        );
    }
}
```

Register in `config/backup.php`:

```php
'health_checks' => [
    \App\Backup\MinimumBackupCount::class => 5,
],
```

## Custom Notification

Extend `Spatie\Backup\Notifications\BaseNotification`. Never put the exception message or trace in a notification: it can carry internals such as file paths, host names, and connection details, and a notification leaves the system (SEC4, SEC7). The backup command already logs and reports the exception, so the notification points to the log. The package's default `BackupHasFailedNotification` sends both the message and the stack trace: report that to the user when the failure notification is enabled.

```php
<?php

declare(strict_types=1);

namespace App\Notifications;

use Illuminate\Notifications\Messages\MailMessage;
use Spatie\Backup\Events\BackupHasFailed;
use Spatie\Backup\Notifications\BaseNotification;

class CustomBackupFailedNotification extends BaseNotification
{
    public function __construct(public BackupHasFailed $event) {}

    public function toMail(): MailMessage
    {
        return (new MailMessage)
            ->error()
            ->subject("Backup failed for {$this->applicationName()}")
            ->line('The backup failed. The cause is in the application log.');
    }
}
```

Map it in `config/backup.php`. Who receives backup notifications, and on which channel, is the user's decision (EVD6):

```php
'notifications' => [
    'notifications' => [
        \App\Notifications\CustomBackupFailedNotification::class => ['mail'],
    ],
],
```

## Events

All events are in `Spatie\Backup\Events`:

- `BackupWasSuccessful` - Backup completed successfully
- `BackupHasFailed` - Backup failed (includes exception and optional backup destination)
- `BackupManifestWasCreated` - File manifest created before zipping
- `BackupZipWasCreated` - Zip archive created (used for encryption hook)
- `DumpingDatabase` - Database dump in progress
- `CleanupWasSuccessful` / `CleanupHasFailed` - Cleanup result
- `HealthyBackupWasFound` / `UnhealthyBackupWasFound` - Monitor result

## Common Pitfalls

- Forgetting to schedule `backup:clean` alongside `backup:run`, causing disk space to fill up
- Not excluding `vendor` and `node_modules` from file backups (excluded by default)
- Setting `only-db` and `only-files` together (mutually exclusive)
- Missing the `ext-zip` PHP extension
- Not configuring the notification `mail.to` address after publishing config
