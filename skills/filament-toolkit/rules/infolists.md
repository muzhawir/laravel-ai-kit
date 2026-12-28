---
name: infolists
description: "Rules for infolist entries: text, icon, image, color, code, key-value, repeatable, and custom entries."
paths:
    - "app/Filament/Resources/**/Schemas/*Infolist.php"
    - "app/Filament/Resources/*/*Resource.php"
references:
    - https://filamentphp.com/docs/5.x/infolists/overview.md
    - https://filamentphp.com/docs/5.x/infolists/text-entry.md
    - https://filamentphp.com/docs/5.x/infolists/icon-entry.md
    - https://filamentphp.com/docs/5.x/infolists/image-entry.md
    - https://filamentphp.com/docs/5.x/infolists/color-entry.md
    - https://filamentphp.com/docs/5.x/infolists/code-entry.md
    - https://filamentphp.com/docs/5.x/infolists/key-value-entry.md
    - https://filamentphp.com/docs/5.x/infolists/repeatable-entry.md
    - https://filamentphp.com/docs/5.x/infolists/custom-entries.md
---

# Infolists

## Overview

> References: https://filamentphp.com/docs/5.x/infolists/overview.md

- Import `Filament\Infolists\Components\TextEntry`, `Filament\Schemas\Components\Icon`, `Filament\Support\Icons\Heroicon`, `Filament\Infolists\Components\IconEntry`.
- Expect the `$get` utility injected into entry configuration functions to retrieve values from the current schema data without running validation on form fields.
- Expect the injected `$parentRepeaterItemIndex` to be the zero-based index of the nearest containing repeater item or builder block, or `0` when neither exists.
- Expect `->default()` to treat its state as if it were real when the entry's state is `null` (image and color entries display the default image or color), unlike `->placeholder()`, which is always text and never treated as real state.
- Never set an entry's label to an empty string to hide it, since that does not communicate the entry's purpose to screen readers; call `->hiddenLabel()` instead, which hides it visually but keeps it accessible.
- Validate that user-controlled data passed to `->url()` does not use a dangerous scheme such as `javascript:` or `data:`, or the application is exposed to XSS; the simplest guard is wrapping the value in Filament's `Str::sanitizeUrl()` helper, which returns `null` for any URL that does not use `http`/`https` (or a relative path).
- Expect an entry with both `->hidden()` and `->visible()` to be shown only when both indicate that it is visible.
- Expect `->hidden()` or `->visible()` with a function depending on a `->live()` field to make a network request each time the schema reloads, since the PHP function cannot be re-run client-side; `->hiddenJs()` and `->visibleJs()` take a JavaScript expression instead, whose `$get()` does not require the depended-on field to be `->live()`.
- Expect an entry with both `->hiddenJs()` and `->visibleJs()` to be shown only when both indicate that it is visible.
- Expect `->hiddenOn()` to overwrite any previous call to `->hidden()`, and vice versa.
- Expect `->visibleOn()` to overwrite any previous call to `->visible()`, and vice versa.
- Expect a `->lazyLoadedState()` entry to start loading when it enters the viewport and to load again whenever the infolist rerenders; only rendered entries are loaded, each ungrouped entry through its own Livewire async action and each group through one, and these actions run concurrently instead of queuing behind other actions on the same Livewire component, although Livewire may still bundle messages across different components, including components with reactive or modelable children.
- Treat `->lazyLoadedState()` loaders as read-only: return the state to display instead of mutating the Livewire component or persisting UI state inside a loader, since each loader runs as a Livewire async action concurrently with other actions on the same component, without ordering guarantees for component mutations.
- Expect a lazy-loaded entry's state to be resolved for rendering only, so other server-side callbacks see `null` when accessing it outside its lazy render (a lazy-loaded `RepeatableEntry` also resolves its state when reconstructing its children for a later child request or action): use record data instead of `$state` for visibility, lazy loading conditions, group names, keys, and action callbacks, and make label and wrapper callbacks, which also run while the entry is loading, support a `null` state.
- Return raw states from the `->state()` function of a `Filament\Support\State\LazyLoadedStateGroup`, which runs once per group request and returns an array keyed by the entry names: the individual entries' `state()` functions are not called for grouped values, and Filament still applies each entry's separator, default state, and formatting.
- Pass a unique `key` to `->lazyLoadedState()` when a group contains entries with the same name for different records (the key is the entry name by default), and process multiple records through the injected `$records` rather than assuming the injected `$record`, evaluated using the first entry in the group request, represents every entry.
- Expect the first member of a group to enter the viewport to start one request for all currently rendered members of its group, including members outside the viewport (only rendered targets are included); give each target a unique key within its group and return every requested key, since duplicate target keys and missing result keys are rejected, while a `null` value is valid.
- Expect a function passed as the group name (to load several entries independently for each record) to be evaluated using the originating entry's utilities, and attach the same group to the entries for that record, keeping the entry names as their default keys.
- Expect repeated calls to `->extraAttributes()` or `->extraEntryWrapperAttributes()` to overwrite the previous attributes by default; pass `merge: true` to merge them instead; when merging, each callback registration is evaluated separately, even if the same callback is registered more than once.
- Name injected utility parameters exactly as documented (`$state`, `$get`, `$record`, `$relatedRecord`, `$operation`, `$livewire`, `$component`); otherwise Filament does not know what to inject.
- Expect the schema not to refresh when a non-reactive form field's value changes, only on the next user interaction that makes a request to the server; make the field `->live()` when something must react to its changes.
- Expect `$relatedRecord` to be available only while an individual relationship value is being evaluated, while `$record` keeps the current schema record; when multiple text values are joined into a comma-separated list, item styling is evaluated for the joined list instead, so use `->badge()` or `->listWithLineBreaks()` to evaluate item styling for each related record.

## Text entry

> References: https://filamentphp.com/docs/5.x/infolists/text-entry.md

- Import `Filament\Infolists\Components\TextEntry`, `Filament\Support\Icons\Heroicon`.
- Expect date formatting methods to use Filament's default timezone when no `->timezone()` is passed to the entry; set that default with `FilamentTimezone::set()` (`Filament\Support\Facades\FilamentTimezone`) in the `boot()` method of a service provider such as `AppServiceProvider`; that default is also used in other places where Filament uses timezones.
- Expect Filament's default timezone to apply only when the entry stores a time: for a date-only entry (`->date()` instead of `->dateTime()`) it is not applied, to prevent timezone shifts on dates without times.
- Expect Filament's built-in HTML sanitizer used by `->html()` to permit inline `style` attributes, so CSS properties like `background: url(...)` or `position: fixed` are not stripped from sanitized HTML; consider restricting the sanitizer's default configuration when the content comes from untrusted users.
- Expect `->html()` to sanitize the HTML before rendering, while an `HtmlString` or a `view()` returned from `->formatStateUsing()` is not sanitized; always ensure such raw HTML is safe before rendering it, since malicious content can lead to XSS.
- Expect `->expandableLimitedList()` to work only with `->listWithLineBreaks()` or `->bulleted()`, where each item is on its own line.
- Name an aggregate entry by Laravel's convention for storing the result: `->avg('users', 'age')` requires the entry name `users_avg_age`.
- Expect `->copyable()` to work only when SSL is enabled for the app.

## Icon entry

> References: https://filamentphp.com/docs/5.x/infolists/icon-entry.md

- Import `Filament\Infolists\Components\IconEntry`.
- Expect Filament to detect a model attribute already cast as `bool` or `boolean`, so `->boolean()` is not needed for it.

## Image entry

> References: https://filamentphp.com/docs/5.x/infolists/image-entry.md

- Import `Filament\Infolists\Components\ImageEntry`.
- Expect an image path in the state to be relative to the root directory of the default storage disk defined in the configuration file (`local` by default, or the `FILESYSTEM_DISK` environment variable); pass another disk name to `->disk()` to deviate from it.
- Set descriptive `->alt()` text so screen reader users understand what each image shows; without it the image is rendered with an empty `alt` attribute, which marks it as decorative for assistive technology.
- Always set meaningful `->alt()` text on an image that links to a URL, since its alt text becomes the accessible name of the link; otherwise screen reader users encounter a link with no name.
- Expect images to use `private` visibility by default unless the disk is named `public`: the default depends on the disk's name, not its filesystem configuration, and Filament attempts to generate temporary URLs for private images when the disk supports them, falling back to permanent URLs when it cannot.
- Enable local temporary URLs by adding `'serve' => true` to the disk's configuration in `config/filesystems.php` when the application uses the `local` disk and needs them.
- Expect `->visibility('public')`, for images that are already publicly accessible, to use permanent URLs without changing the disk or making private files publicly accessible.
- Expect the entry to check on the backend whether the images exist when the schema loads, to prevent errors for missing files, which can be time-consuming with remote storage and many images; call `->checkFileExistence(false)` to disable it.
- Expect each call to `->extraImgAttributes()` to overwrite the attributes of previous calls.

## Color entry

> References: https://filamentphp.com/docs/5.x/infolists/color-entry.md

- Import `Filament\Infolists\Components\ColorEntry`.
- Expect `->copyable()` to work only when SSL is enabled for the app.

## Code entry

> References: https://filamentphp.com/docs/5.x/infolists/code-entry.md

- Import `Filament\Infolists\Components\CodeEntry`.
- Install the `phiki/phiki` Composer package before using the code entry: Filament does not include it by default, so you choose its major version explicitly, since major versions can have different grammars and themes available.
- Expect a PHP array as the entry's content to be converted to a JSON string automatically, with the grammar set to `Grammar::Json`; `->jsonFlags()` customizes the `JSON_` flags used during the conversion.
- Expect `->copyable()` to work only when SSL is enabled for the app.

## Key-value entry

> References: https://filamentphp.com/docs/5.x/infolists/key-value-entry.md

- Import `Filament\Infolists\Components\KeyValueEntry`.
- Add an `array` cast to the model property when saving the entry's one-dimensional JSON object or PHP array with Eloquent.

## Repeatable entry

> References: https://filamentphp.com/docs/5.x/infolists/repeatable-entry.md

- Import `Filament\Infolists\Components\RepeatableEntry`, `Filament\Infolists\Components\RepeatableEntry\TableColumn`, `Filament\Infolists\Components\TextEntry`.
- Expect the string passed to the `->width()` method of a `TableColumn` to be passed directly to the `style` attribute of the column header.
- Keep the loaders of a lazy-loaded `RepeatableEntry` read-only and its item keys stable: when a later request needs a child, Filament runs the necessary lazy parent loaders again to reconstruct it from current server-side data (unrelated lazy parents remain deferred, and a grouped parent uses its group loader with only the parent being reconstructed included in `$components` and `$records`), so an unstable key can make an action refer to a different item after reordering; consider application-level caching when reconstructing the parent is expensive.
- Expect `->maxItemsForProcessing()` to be disabled by default; once set, an entry with more items than the limit makes Filament abort with an HTTP 413 response before building its item schemas, without truncating the data, in the table layout too, and `null` disables it.
- Choose a `->maxItemsForProcessing()` limit that accommodates the existing records you need to display, because it also applies to existing data loaded from the database: a record above the limit cannot be displayed through that infolist until you raise the limit or correct its data elsewhere.
- Expect a global processing limit set with `RepeatableEntry::configureUsing()` in a service provider's `boot()` method not to apply to repeaters and builders, which have independent defaults; an individual entry's `->maxItemsForProcessing()` still overrides it, and `null` disables it there.
- Never treat `->maxItemsForProcessing()` as a security boundary or a guarantee of request duration: it is an opt-in performance safeguard that applies to each repeatable entry separately, not to the total number of nested items or fields in a request, and a parent's limit does not limit the number of items in its nested components.
- Expect Filament to count the normalized items only before building their schemas: database loading, state callbacks, and materializing generators or other iterables can still take place before this check, and the limit bounds neither that earlier work nor the cost of rendering individual items.

## Custom entries

> References: https://filamentphp.com/docs/5.x/infolists/custom-entries.md

- Import `Filament\Infolists\Components\Entry`.
- Expect infolist entries not to be Livewire components: defining public properties and methods on an entry class does not make them accessible in the Blade view; a public method defined on the entry class is reached in the view as a variable function instead (`$getSpeed()`).
- Expect the Blade view not to refresh when a non-reactive form field's value changes, only on the next user interaction that makes a request to the server; make the field `->live()` when something must react to its changes.
- To allow utility injection in a custom configuration method, type its parameter and property to accept a `Closure`, and pass the stored value to `$this->evaluate()` in the getter, so utilities are injected into a user's function and a static value is returned as is.
- Expect only methods marked with `#[Exposed]` (`Filament\Support\Components\Attributes\Exposed`) to be callable from JavaScript, as a security measure against arbitrary method execution.
- Call an exposed method in the Blade view by its `$`-prefixed name (`$getWaveformData()`), passing arguments as an object keyed by PHP parameter name; call a method whose name collides with a built-in utility or an Alpine magic through `$callSchemaComponentMethod('getWaveformData')`.
- Expect calling an exposed method to re-render the Livewire component by default; add Livewire's `#[Renderless]` attribute alongside `#[Exposed]` when the method does not need to update the UI.

---

## Project Conventions

### Show a dash for empty entries and hide state-scoped ones

> Extends:
>
> - [Overview](#overview)
> - [Text entry](#text-entry)

- Give every entry an explicit `->label()` in the app's language.
- Pass `'-'` to `->placeholder()` on every nullable or optional entry, the `created_at` and `updated_at` timestamps included.
- Give an entry or section that is meaningful in only one record state `->visible(fn (Post $record): bool => ...)` instead of rendering it empty (`deleted_at` only while `$record->trashed()`, an archive date only once the status is archived); neither it nor the entries of such a section need a placeholder.
- Format business dates with `->date(format: 'd F Y')` and timestamps with `->dateTime(format: 'd F Y - H:i')`.
- Render an enum entry with `->badge()` only; its label and color come from the enum's `HasLabel` and `HasColor` (`advanced.md` → "Let every enum describe itself").

### Set identity and reference numbers in monospace

> Extends: [Text entry](#text-entry)

- Add `->fontFamily(FontFamily::Mono)` to numeric identity, document, and reference numbers (national IDs, tax numbers, decree and certificate numbers) and to an external system's record ID, but not to phone numbers.

```php
TextEntry::make('reference_number')
    ->label('Reference number')
    ->fontFamily(FontFamily::Mono)
    ->placeholder('-');
```
