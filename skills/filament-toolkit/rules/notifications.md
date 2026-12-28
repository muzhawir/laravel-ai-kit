---
name: notifications
description: "Rules for flash, database, and broadcast notifications."
paths:
    - "app/Filament/**/Helpers/*.php"
    - "app/Filament/**/Concerns/*.php"
    - "app/Filament/Resources/**/Actions/*Action.php"
    - "app/Filament/Resources/**/Pages/*.php"
    - "app/Filament/Resources/**/Tables/*Table.php"
    - "app/Providers/Filament/*PanelProvider.php"
    - "app/Filament/Pages/**/*.php"
    - "app/Jobs/*.php"
references:
    - https://filamentphp.com/docs/5.x/notifications/overview.md
    - https://filamentphp.com/docs/5.x/notifications/database-notifications.md
    - https://filamentphp.com/docs/5.x/notifications/broadcast-notifications.md
---

# Notifications

## Overview

> References: https://filamentphp.com/docs/5.x/notifications/overview.md

- Import `Filament\Notifications\Notification`, `Filament\Actions\Action`.
- Expect `->title()` and `->body()` text to accept basic, safe HTML elements, and Laravel's `Str::markdown()` helper to generate safe HTML from Markdown for them.
- Consider restricting the default configuration of Filament's built-in HTML sanitizer when your content comes from untrusted users: it permits inline `style` attributes to support rich text formatting (font colors, text highlighting, image sizing), so CSS properties like `background: url(...)` or `position: fixed` are not stripped from sanitized HTML.
- Expect `->status()` with `success`, `warning`, `danger`, or `info`, or the dedicated `->success()`, `->warning()`, `->danger()`, and `->info()` methods, to set the icon and color matching that status, instead of setting them manually.
- Make a notification `->persistent()` when it contains information or a function that is not available elsewhere on the page, so users can choose when to close it.
- Expect actions hidden with `->hidden()`, `->visible()`, or `->authorize()` to be left out of the notification, with their visibility checked once, when the notification is sent: a condition on the current user describes the sender of a database or broadcast notification, not its recipient.
- Validate that user-controlled data passed to an action's `->url()` does not use a dangerous scheme such as `javascript:` or `data:`, since failing to do so could expose the application to XSS; the simplest guard is wrapping the value in Filament's `Str::sanitizeUrl()` helper, which returns `null` for any URL that does not use `http`/`https` (or a relative path).
- Close a sent notification on demand by dispatching a `close-notification` browser event on the window, with the notification's ID in the event (from Livewire, `$this->dispatch('close-notification', id: $notificationId)`); prefer persisting the random ID from `->getId()`, the recommended approach because IDs are generated uniquely and the wrong notification is never closed; when the random ID cannot be persisted, pass a custom ID to `Notification::make()`, and expect sending multiple notifications with the same ID to risk unexpected side effects.

## Database notifications

> References: https://filamentphp.com/docs/5.x/notifications/database-notifications.md

- Import `Filament\Notifications\Notification`, `Filament\Panel`.
- Add the Laravel notifications table to the database before using database notifications; on PostgreSQL make its `data` column `json()` (`$table->json('data')`), and with UUIDs on the `User` model make its `notifiable` column `uuidMorphs()` (`$table->uuidMorphs('notifiable')`).
- Call `->databaseNotifications()` in a panel's configuration to receive database notifications in that panel.
- Keep the queue running to receive database notifications: Laravel sends them using the queue.
- Expect opening the database notifications modal to fetch the latest notifications; polling or websockets can keep the unread count updated while the modal is closed.
- Expect Livewire to poll for new database notifications every 30 seconds by default (`->databaseNotificationsPollingInterval('30s')` on the panel), which increases server load; `->databaseNotificationsPollingInterval(null)` disables polling completely.
- Configure websockets in the panel before passing `isEventDispatched: true` to `->sendToDatabase()`, which dispatches a `DatabaseNotificationsSent` event so new notifications are fetched immediately for the user.

## Broadcast notifications

> References: https://filamentphp.com/docs/5.x/notifications/broadcast-notifications.md

- Import `Filament\Notifications\Notification`.
- Expect Filament to send flash notifications via the Laravel session by default; to deliver one to a user in real time (e.g. from a queued job after it finishes), send it with `->broadcast($recipient)`, `->toBroadcast()` in `notify()`, or `->getBroadcastMessage()` from a notification class's `toBroadcast()`.
- Install Laravel Echo and a server-side websockets integration like Pusher before sending broadcast notifications.
- Wire websockets into a panel before relying on them: configure Laravel broadcasting with a server-side websockets integration, publish the Filament configuration (`--tag=filament-config`), uncomment and configure the `broadcasting.echo` section of `config/filament.php`, ensure the relevant `VITE_*` entries exist in `.env`, then clear the route and config caches so the configuration takes effect.

---

## Project Conventions

### Title and word every notification like its siblings

> Extends: [Overview](#overview)

- Give every notification a `->title()` and a `->body()`, written in the language nearby actions, pages, and helpers already use.

### Send a danger notification from guards outside the action lifecycle

> Extends: [Overview](#overview)

For relation-protection `->before()` guards, cross-field business rules validation cannot catch, and domain exceptions a model invariant throws, send a `danger` notification from a shared guard helper or concern, never inline in a page, table, resource, or relation manager class, then stop the operation:

```php
Notification::make()
    ->title($title ?? self::DEFAULT_TITLE)
    ->body($body ?? self::DEFAULT_BODY)
    ->danger()
    ->send();

$action->cancel(); // inside an action's before() guard
throw (new Halt)->rollBackDatabaseTransaction(); // inside a page save or handleRecordUpdate() override
throw new Halt; // only before any write: Filament commits the page's transaction on a plain Halt
```

- Catch a domain exception that escapes an action in one trait implementing Livewire's `exception{TraitName}()` hook: notify, call `$this->unmountAction(cancelParentActions: true)` when an action is mounted, then `$stopPropagation()`; let every other exception propagate.
- Use the exception's own message as the body only when the domain wrote it for operators; never show a database or framework message.

### Keep database notifications for results the user comes back to

> Extends:
>
> - [Database notifications](#database-notifications)
> - [Broadcast notifications](#broadcast-notifications)

- Send a flash notification (`->send()`, `->successNotification()`, `->failureNotification*()`) for every result shown while the user waits on the page.
- When an action queues work, flash an `->info()` notification saying the work started and that a notification will follow; never wait for the job in the request.
- Send a database notification with `->sendToDatabase($user)` only from queued work started by a user: its success, and its failure from the job's `failed()` method, so the user never waits for a notification that will not come. Work started by the system (a schedule, an observer) logs instead.
- Give a database notification that announces a file a download action whose `->url()` is a temporary signed route and that calls `->markAsRead()`.
- Leave import and export completion to Filament's own database notification, worded through the shared traits (`actions.md` → "Import and export through one shared library").
- Add no broadcast notification without a real requirement, since it needs the whole websocket stack.
