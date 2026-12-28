---
name: actions
description: "Rules for actions: triggers, modals, grouping, the built-in create, edit, view, delete, replicate, force-delete, and restore actions, and import and export."
paths:
    - "app/Filament/Resources/**/Actions/*Action.php"
    - "app/Filament/Resources/**/Pages/*.php"
    - "app/Filament/Resources/**/Tables/*Table.php"
    - "app/Filament/Resources/*/*Resource.php"
    - "app/Filament/Resources/**/RelationManagers/*.php"
    - "app/Filament/Components/*Action*.php"
    - "app/Filament/Imports/**/*.php"
    - "app/Filament/Exports/**/*.php"
    - "app/Providers/AppServiceProvider.php"
references:
    - https://filamentphp.com/docs/5.x/actions/overview.md
    - https://filamentphp.com/docs/5.x/actions/modals.md
    - https://filamentphp.com/docs/5.x/actions/grouping-actions.md
    - https://filamentphp.com/docs/5.x/actions/create.md
    - https://filamentphp.com/docs/5.x/actions/edit.md
    - https://filamentphp.com/docs/5.x/actions/view.md
    - https://filamentphp.com/docs/5.x/actions/delete.md
    - https://filamentphp.com/docs/5.x/actions/replicate.md
    - https://filamentphp.com/docs/5.x/actions/force-delete.md
    - https://filamentphp.com/docs/5.x/actions/restore.md
    - https://filamentphp.com/docs/5.x/actions/import.md
    - https://filamentphp.com/docs/5.x/actions/export.md
---

# Actions

## Overview

> References: https://filamentphp.com/docs/5.x/actions/overview.md

- Import `Filament\Actions\Action`, `Filament\Schemas\Components\Actions`, `Filament\Forms\Components\TextInput`, `Filament\Notifications\Notification`.
- Never use a model stored in a public Livewire property (such as `$client` or `$post`) in an action as it stands: Filament does not re-query or authorize it on later requests, so re-query and authorize it before use, including any tenant or ownership restrictions the application requires; for `->url()` actions, authorize access in the destination route or page.
- Call `->accessSelectedRecords()` before injecting `$selectedRecords` or `$selectedRecordsQuery` in a table action; expect `$selectedRecords` to be filtered by individual record authorization only when it is enabled, and never treat `$selectedRecordsQuery` as authorized: individual record authorization has not been applied to it.
- Expect `$schemaGet` (actions in schemas only) to read schema data without running validation on form fields.
- Validate user-controlled data passed to `->url()` so the URL never uses a dangerous scheme such as `javascript:` or `data:`, which exposes the application to XSS; the simplest guard is wrapping the value in `Str::sanitizeUrl()`, which returns `null` for any URL that does not use `http`/`https` or a relative path.
- Give every `->link()` trigger a label: link triggers must have one.
- Never assume injected `$data` holds the current submitted modal values in availability callbacks such as `->authorize()`, `->visible()`, `->hidden()`, and `->disabled()`: they can run before the modal schema is validated and its submitted data is assigned to the action, so `$data` may be empty or contain previously assigned action data; use inputs available before validation, such as the current user, record, arguments, or Livewire state. Validated modal values are assigned before the `->before()` hook and the `->action()` callback run.
- Reject unauthorized values during validation, before state dehydration and automatic relationship saving, when authorization depends on submitted form values: the `->before()` hook receives assigned, validated `$data` before automatic relationship saving but after dehydration hooks, and the `->action()` callback runs after automatic relationship saving and is not a general pre-mutation authorization boundary; keep custom dehydration hooks free of unauthorized side effects, and never use unvalidated raw form state as an authorization boundary.
- Expect policy-backed CRUD actions such as `CreateAction`, `EditAction`, and `DeleteAction` in a panel resource or relation manager to use the resource or related model's policy; by default a missing policy or policy method allows access, and skipping resource authorization bypasses the resource's policy checks.
- Expect built-in bulk delete, force-delete, and restore actions to check their `*Any()` abilities rather than each record's policy, unless individual record authorization is enabled.
- Expect none of these policy defaults on custom actions or in standalone Livewire components.
- Authorize attach, associate, detach, dissociate, and Select option actions explicitly when access must be restricted.
- Expect `->authorizationTooltip()` and `->authorizationNotification()` to hide the action instead when the denial carries no message (the policy returns plain `false`, or a `Gate::before()` hook short-circuits the check), unless a fallback message is supplied with `->authorizationMessage()`.
- Pass `merge: true` to `->extraAttributes()` to merge with earlier calls: by default, calling it multiple times overwrites the previous attributes; when merging, each callback registration is evaluated separately, even if the same callback is registered more than once.
- Never expect an `->actionJs()` action to open a modal or perform any server-side processing: it is for simple client-side interactions only; use `->action()` when PHP code must run.
- Never add user input directly into the JavaScript string passed to `->actionJs()`: it is executed in the browser, so this opens cross-site scripting (XSS) vulnerabilities; never evaluate user input from `$get()` as JavaScript code, and use it only as a string value.
- Expect an unqualified URL action link (`?action=`, `?tableAction=`) to target the page, not its embedded Livewire components.
- Keep route, page, component, and action authorization in place for actions opened from a URL (`?action=`, `?tableAction=`): targeting routes the link and does not authorize access.
- Expect table records opened from a URL to be resolved through the target component's table query or relationship, not a global model lookup.
- Validate and authorize the use of URL arguments and context (`actionArguments`, `tableActionArguments`, `actionContext`) in the action: they are user-controlled input.
- Never put unconfirmed mutations in modal initialization hooks: URL mounting forces `mountedFromUrl` to `true` and does not execute modal-less actions automatically, but modal initialization hooks still run.
- Override `getDefaultActionUrlIdentifier()` on a relation manager or another Livewire component using `InteractsWithActions` to open URL actions on it: components returning `null` (the default outside pages) do not automatically open URL actions.
- Return from `getDefaultActionUrlIdentifier()` a stable identifier unique to each component instance on the page; never Livewire's runtime component ID, and never the reserved `page` identifier for an embedded component.
- Render `<x-filament-actions::modals />` in custom component views that open URL actions; Filament tables already include it.
- Select an inactive tab in the link itself, through the page's existing URL state, when the target component is inside it: the action target does not select tabs or render otherwise absent components.
- Expect a URL action to be initialized once per component lifetime, and actions on lazy tables to wait until the table has loaded; prefer linking to one action at a time rather than combining `action` and `tableAction`.
- Expect table action parameters to remain in the URL after the action closes (ordinary action parameters are removed), so a newly mounted component, including after navigation or destroying and recreating a child, can consume the link again.
- Name injected utility parameters exactly as documented (`$record`, `$data`, `$arguments`, `$livewire`, `$action`, …): otherwise Filament does not know what to inject.
- Expect `$schemaOperation` (actions in schemas only) to be the operation of the schema containing the action, which may be `create`, `edit`, `view`, or a custom operation name; for an action inside another action's modal schema it is the containing modal's operation: an action defined in a `manage` modal's schema receives `manage`, while components in its own nested `edit` modal receive `manage.edit`.
- Expect `->rateLimit()` to limit attempts per minute per user IP address and, when the action opens a modal, to apply when the modal is submitted; the limit is separate for each IP address, Livewire component class, and action context including its arguments and record, never combined across records or arguments, so use a custom rate limit key for a shared limit such as a per-user quota across records.
- Call `$action->halt()` in `->mountUsing()` to stop the modal from opening when rate limiting on open: returning from `->mountUsing()` alone does not stop it; this limits modal openings, not submissions, so keep submission-time limiting when the operation also needs it, and fill the schema in `->mountUsing()` as well when the action has form fields.

## Modals

> References: https://filamentphp.com/docs/5.x/actions/modals.md

- Import `Filament\Actions\Action`, `Filament\Forms\Components\TextInput`, `Filament\Support\View\Components\ModalComponent`, `Filament\Forms\Components\Select`.
- Never expect a confirmation modal from `->requiresConfirmation()` on an action that sets a `->url()` instead of an `->action()`: it is not available there; redirect to the URL within the `->action()` closure instead.
- Set a `->modalHeading()` whenever using `->modalEyebrow()`: the eyebrow requires a heading, and it is not included in the modal's accessible name.
- Expect a modal schema's operation to be, by default, the action name used to mount it (`EditAction::make('updateAuthor')` uses `updateAuthor`, not `edit`), and for nested actions to include the mounted parent action names, separated by dots (`manage.edit`, then `manage.edit.confirm`): it is based on the mounted action names, not the action classes or the resource page containing the action. `$operation` injected into a schema component's callback, or read in its Blade view, receives this value, unlike `$schemaOperation` in an action callback, which reads the operation of the schema containing the action.
- List every operation a condition must match, such as `->disabledOn(['edit', 'manage.edit'])` to support both standalone and nested edit modals: a schema has one operation, and `->disabledOn()`, `->hiddenOn()`, `->visibleOn()`, and `->readOnlyOn()` match the entire value, so `->disabledOn('edit')` does not disable a field in a `manage.edit` modal.
- Read the values an action with `->disabledSchema()` needs from its `$record`: the form is still validated when submitted and the action still runs, but the fields are not passed to the action's `$data` and their relationships are not saved automatically, even for fields using `->saved()` or `->dehydrated()`.
- Define a `->steps()` array of `Step` objects instead of a `->schema()` to render a wizard in a modal.
- Call `$form->fill()` inside `->mountUsing()` whenever overriding it: Filament uses `->mountUsing()` by default to initialize the form; to populate the form there, pass an array to `fill()` instead of using `->fillForm()` on the action.
- Expect an action nested in `->extraModalFooterActions()` to be independent of its parent: running it does not run the parent action; call `->cancelParentActions()` on it to cancel the parent (or pass a parent name to cancel only that parent and its children).
- Never rely on `getRawData()` of an injected `$parentAction` being valid: raw data is not validated since the parent has not been submitted; use `getValidatedData()` instead when the nested action relies on valid data.
- Call `getValidatedData()` from `->mountUsing()` when the nested action has a modal of its own, so the `ValidationException` thrown for an invalid parent schema is reported before that modal opens; without a modal of its own, the parent's modal reports the errors.
- Use the data `getValidatedData()` returns to check what the user has entered, never to save it: it validates without submitting the parent action and skips `beforeStateDehydrated()` hooks, so a newly uploaded file can remain a `TemporaryUploadedFile` instead of a stored path and rich editor content can hold the `data-id` of a new upload as the browser submitted it instead of a stored path; it also skips `mutateDataUsing()`, `beforeFormValidated()`, and `afterFormValidated()`.
- Expect `fillData()` on a mounted parent action to ignore keys that do not belong to schema fields and to leave validation until the parent action is submitted.
- Expect `->modalClickThrough()` to disable closing by clicking away automatically.
- Expect `->cancelParentActions()` to cancel parents only when the child action is run: closing the child's modal (Escape, backdrop, close button) by default closes only that modal and leaves parent actions mounted; call `->cancelParentActionsOnClose()` to also cancel them on close.
- Expect a Livewire component to hold at most 20 mounted actions at once, each child action opened from another action's modal included: with 20 mounted, running another action from the top modal does nothing, even if it does not open a modal, and the mounted actions stay open; override `getMaxMountedActions()` on the Livewire component, such as a page, to change the limit.
- Expect modal configuration methods such as `->modalHeading()` to execute more than once, because Filament also uses them to decide whether to render the modal; `->modal()` skips that check, which matters when they run database queries or other heavy operations.
- Pass `merge: true` to `->extraModalWindowAttributes()` and `->extraModalOverlayAttributes()` to merge with earlier calls: by default, calling them multiple times overwrites the previous attributes.

## Grouping actions

> References: https://filamentphp.com/docs/5.x/actions/grouping-actions.md

- Import `Filament\Actions\ActionGroup`.
- Use distinct `->label()` values when rendering multiple groups together, so users can distinguish their triggers, including when only icons are visible.
- Call `->dropdown(false)` on a nested `ActionGroup` to put its actions inside the parent dropdown, separated by dividers, instead of a new nested dropdown.

## Create action

> References: https://filamentphp.com/docs/5.x/actions/create.md

- Import `Filament\Actions\CreateAction`.
- Expect `->beforeFormFilled()` and `->afterFormFilled()` to run around populating the form fields with their default values, `->beforeFormValidated()` and `->afterFormValidated()` around validating them when the form is submitted, and `->before()` and `->after()` around saving them to the database.
- Call `$action->halt()` from inside a lifecycle hook or mutation method to halt the entire creation process; call `$action->cancel()` instead when the action modal must close too.
- Expect "create and create another" to clear all the form data by default; pass the fields to keep, or a function returning the `$data` to keep, to `->preserveFormDataWhenCreatingAnother()`.

## Edit action

> References: https://filamentphp.com/docs/5.x/actions/edit.md

- Import `Filament\Actions\EditAction`.
- Add every column holding binary data that is not valid UTF-8 (such as a `geometry`, `point`, or `blob` column) to the model's `$hidden` array: Filament fills the form from the record's array representation, which is sent to the browser as part of the Livewire request, so such a column cannot be serialized to JSON and the modal fails to open, often with no error in the Laravel log; this applies equally to the View and Replicate actions.
- Halt from `->before()`, `->mutateDataUsing()`, or an earlier hook to stop before any relationships are saved: the form's relationships are saved before the `->using()` function is called, including deleting files removed from Spatie Media Library fields and rich editor file attachments stored in the media library that the content no longer uses; when the `->using()` function halts or throws an exception, these changes are undone only when database transactions are enabled and the transaction is rolled back, and deleted files are never restored. `$action->halt()` commits the transaction, and `$action->halt(true)` rolls it back.
- Expect `->beforeFormFilled()` and `->afterFormFilled()` to run around populating the form fields from the database, `->beforeFormValidated()` and `->afterFormValidated()` around validating them when the form is saved, and `->before()` and `->after()` around saving them to the database.

## View action

> References: https://filamentphp.com/docs/5.x/actions/view.md

- Expect every form field in the `ViewAction` modal to be disabled, so the user cannot edit it.

## Delete action

> References: https://filamentphp.com/docs/5.x/actions/delete.md

- Import `Filament\Actions\DeleteAction`, `Filament\Actions\DeleteBulkAction`.
- Expect `DeleteBulkAction` by default to load all selected Eloquent records into memory before looping over them and deleting them one by one; when deleting a large number of records, `->chunkSelectedRecords()` with a chunk size fetches fewer records at a time and reduces memory usage.
- Call `->fetchSelectedRecords(false)` only when the bulk delete needs neither individual record policy authorization (such as `->authorizeIndividualRecords('delete')`) nor model events such as `deleting` and `deleted`: it deletes the records directly in the database without fetching them into memory, so neither runs.

## Replicate action

> References: https://filamentphp.com/docs/5.x/actions/replicate.md

- Import `Filament\Actions\ReplicateAction`.
- Expect `->before()` to run before the record has been replicated, `->beforeReplicaSaved()` after it has been replicated but before the replica is saved to the database, and `->after()` after the replica has been saved.

## Force-delete action

> References: https://filamentphp.com/docs/5.x/actions/force-delete.md

- Import `Filament\Actions\ForceDeleteAction`, `Filament\Actions\ForceDeleteBulkAction`.
- Expect `ForceDeleteBulkAction` by default to load all selected Eloquent records into memory before looping over them and deleting them one by one; when force-deleting a large number of records, `->chunkSelectedRecords()` with a chunk size fetches fewer records at a time and reduces memory usage.
- Call `->fetchSelectedRecords(false)` only when the bulk force-delete needs neither individual record policy authorization (such as `->authorizeIndividualRecords('forceDelete')`) nor model events such as `forceDeleting` and `forceDeleted`: it deletes the records directly in the database without fetching them into memory, so neither runs.

## Restore action

> References: https://filamentphp.com/docs/5.x/actions/restore.md

- Import `Filament\Actions\RestoreAction`, `Filament\Actions\RestoreBulkAction`.
- Expect `RestoreBulkAction` by default to load all selected Eloquent records into memory before looping over them and restoring them one by one; when restoring a large number of records, `->chunkSelectedRecords()` with a chunk size fetches fewer records at a time and reduces memory usage.
- Call `->fetchSelectedRecords(false)` only when the bulk restore needs neither individual record policy authorization (such as `->authorizeIndividualRecords('restore')`) nor model events such as `restoring` and `restored`: it restores the records directly in the database without fetching them into memory, so neither runs.

## Import action

> References: https://filamentphp.com/docs/5.x/actions/import.md

- Import `Filament\Actions\Imports\ImportColumn`, `Filament\Actions\ImportAction`, `Filament\Actions\Imports\Models\Import`, `Filament\Actions\Imports\Importer`.
- Publish and run the Laravel job batches and database notifications migrations and the `filament-actions-migrations`: importing uses job batches and database notifications, and stores information about imports in Filament's own tables.
- Make the `data` column of the notifications migration use `json()` on PostgreSQL, and its `notifiable` column use `uuidMorphs()` when the `User` model uses UUIDs.
- Give each `ImportAction` a unique name in `make()` when more than one is in the same place.
- Call `->requiredMapping()` on every column that is required in the database, and also give it a `->rules(['required'])` validation rule: a column that is not mapped is not validated, since there is no data to validate.
- Use `->requiredMappingForNewRecordsOnly()` instead of `->requiredMapping()` when the import also updates existing records but the column is required only when creating; then a row whose `resolveRecord()` returns an unsaved model fails when the column is not mapped, with a message added to the failed rows CSV after every row has been analyzed.
- Expect rows that fail `->rules()` validation not to be imported: they are compiled into a "failed rows" CSV the user downloads after the import finishes.
- Pass the backed enum class to `->enum()` so a value that is not a case of the enum fails validation instead of reaching the model's cast and throwing a `ValueError`; with `->multiple()`, each item in the array is validated against the enum; empty cells are not validated against the enum, so add a `required` rule to reject them.
- Accept `null` in every `->castStateUsing()` function, which casts the CSV data before validation: an empty cell is passed to it as `null`, built-in casting methods such as `->numeric()` and `->boolean()` also leave an empty cell as `null`, and a column handling multiple values (`->multiple()`) removes empty items, so an empty cell is passed as an empty array.
- Expect `->relationship()` to support only `BelongsTo` and `BelongsToMany` relationships, and by default to read the cell as the related record's primary key; Filament adds validation to every relationship column, so a value whose related record cannot be found fails validation; set a `BelongsToMany` relationship column to `->multiple()` with the correct separator between values.
- Return `null` for a blank cell from a `resolveUsing` function, which receives it as `null`, so its query does not match records where the column is `NULL`.
- Validate that a `resolveUsing` function returning a collection for a `BelongsToMany` relationship resolves every requested value: Filament cannot determine which input value each returned record represents.
- Call `->sensitive()` on an `ImportColumn` to keep its data out of the failed rows logged to the database, so sensitive data is not stored in plain text.
- Add per-record authorization when users should only be able to update certain records: importing does not automatically check model policies.
- Expect `resolveRecord()`, called for each CSV row, to create a new record for each row by default; return an existing record from it (such as with `firstOrNew()`) to update existing records instead.
- Check the matched value first in `resolveRecord()` when the column you match on is not required and can be `NULL` in the database, and return a new record for a blank cell (or `null` in an importer that only updates existing records): `resolveRecord()` runs before the row is validated, so a blank cell would match the first record where that column is `NULL`, and update it.
- Expect a blank CSV column that is mapped and not required by validation to be imported as `null` by default, overwriting the database value; call `->ignoreBlankState()` to keep the existing value instead.
- Bind a different owner model to `Illuminate\Contracts\Auth\Authenticatable` in a service provider's `register()` method when imports are not owned by `App\Models\User`, and pass its table name to `constrained()` on the `imports` table's `user_id` column when it uses a table other than `users`; when the application uses multiple authenticatable models, prefer a polymorphic user relationship, which the docs recommend even if only one model can own imports: replace that column with `morphs('user')` and call `Import::polymorphicUserRelationship()` in a service provider's `boot()` method.
- Expect each chunk of the CSV (100 rows by default) to be processed in its own queued job; reduce `->chunkSize()` when importing large CSV files runs into memory or timeout issues.
- Pass `->csvEncoding()` a canonical encoding name returned by `mb_list_encodings()` (such as `Windows-1252` or `SJIS-win`) when the encoding of the CSV files is known: automatic detection can select the wrong encoding, encoding aliases such as `CP1252` are not accepted, and the encoding applies to both column headers and row data.
- Expect a comma delimiter by default; pass `->csvDelimiter()` a single character only, otherwise an exception is thrown.
- Call `setEscape('')` on a custom League CSV reader or writer used to exchange CSV with Filament: Filament reads and writes CSV using doubled double quotes inside quoted fields, with PHP's proprietary backslash escape disabled.
- Expect only one job at a time to be processed from each import, through the `WithoutOverlapping` middleware of the importer's `getJobMiddleware()`; chunks that cannot acquire the lock are released back to the queue with a five-second delay that still counts as a job attempt: for long imports on the database queue, widen a tinyint `attempts` column to an unsigned integer with an application migration, and on SQS give the source queue's redrive policy a `maxReceiveCount` that allows these extra deliveries.
- Never call a trait lifecycle hook (named with the trait's name as suffix, such as `afterSaveLogsImports()`) from the importer's own hook: the importer's own hook is called first, then each trait hook, including hooks from traits used by other traits, automatically.
- Expect by default only the user who started the import to access its failure CSV file; defining an `ImportPolicy` replaces that check with the policy's `view()` method, so add the starter check to the policy to keep it.
- Expect a queued import started while a Filament panel is current to restore the originating panel and importing user and recheck `canAccessPanel()` before processing each chunk, failing the chunk without processing its rows when the user no longer has access; users who do not implement `FilamentUser` are only allowed in the `local` environment.
- Expect an import started outside a Filament panel to receive neither the `canAccessPanel()` nor the `canAccessTenant()` recheck; add custom importer job middleware when the application needs additional authorization revocation checks.
- Expect the import system to perform no per-record authorization when creating or updating records: `resolveRecord()`, `fillRecord()`, and `saveRecord()` process each row without consulting Laravel policies, so a user allowed to trigger an import can create or update any record the importer supports.
- Authorize an update against the record as it is stored in the database in the importer's `beforeFill()` hook (throwing a `Filament\Actions\Imports\Exceptions\RowImportFailedException` to fail the row) when per-record authorization is needed: the `beforeSave()`, `beforeCreate()`, and `beforeUpdate()` hooks run after the CSV data has been filled into the record, so a policy called from them sees the values from the CSV instead of the stored values.
- Check the new values a row sets, such as an owner column, with validation rules or an additional check in `beforeCreate()` or `beforeUpdate()`: a check in `beforeFill()` does not restrict which values the CSV may set.
- Implement per-record authorization checks when untrusted users may trigger imports, to prevent unauthorized record creation or modification.
- Expect an `ImportAction` started in a tenant-aware panel with a current tenant to restore that panel and tenant for each chunk (applying the resources' tenant global scopes and new-record association, rechecking `canAccessPanel()`, and checking with `canAccessTenant()` that the tenant still exists and the importing user can still access it, failing the chunk without processing its rows when either check is denied), but never to apply custom `Resource::getEloquentQuery()` restrictions or replace per-record authorization.
- Add your own tenant constraints and associations for models without a tenant-scoped resource in the panel, queries that remove tenant scopes, and imports started outside this context.
- Expect the restored tenant context to cover row processing and importer lifecycle hooks only, not custom job middleware or batch completion callbacks.
- Expect the failure CSV to use the original row values rather than any transformation made by the importer, so by default values beginning with `=`, `+`, `-`, or `@` appear unchanged and may run as formulas in spreadsheet software, a security risk when the uploaded CSV came from an untrusted source; changing `$this->data` in importer lifecycle hooks does not sanitize it, so make users aware of this risk when reviewing failure CSVs, or opt in to the built-in protection with `protected static bool $shouldPreventFormulaInjection = true` on the importer or `Importer::preventFormulaInjection()` in a service provider's `boot()` method.
- Expect the failure CSV protection to prefix with `'` every cell beginning with `=`, `+`, `-`, `@`, a tab, a carriage return, or a byte order mark, to leave purely numeric strings such as `+42` or `-5` unchanged, and to apply to the whole file rather than to individual columns, since the failure CSV includes every uploaded column, mapped or not.
- Enable the formula injection protection only when the uploaded files may come from an untrusted source: it is opt in and disabled by default because the failure CSV is meant to be corrected and re-uploaded, and its single-quote prefix can alter legitimate data (a phone number `+44 1234 567890` becomes `'+44 1234 567890` and is then imported with the leading quote).

## Export action

> References: https://filamentphp.com/docs/5.x/actions/export.md

- Import `Filament\Actions\Exports\ExportColumn`, `Filament\Actions\ExportAction`, `Filament\Actions\Exports\Models\Export`, `Filament\Actions\Exports\Enums\ExportFormat`.
- Publish and run the Laravel job batches and database notifications migrations and the `filament-actions-migrations`: exporting uses job batches and database notifications, and stores information about exports in Filament's own tables.
- Expect every column to be selected by default when the user chooses the columns to export; call `->enabledByDefault(false)` to keep a column selectable but unchecked, which also keeps it unchecked under `->enableVisibleTableColumnsByDefault()`.
- Use `->hidden()` or `->visible()` to keep a column out of the column selection form and never write it to the exported file; their closures cannot depend on row data, because export columns are resolved without a record, so base them only on schema-level conditions such as the authenticated user, feature flags, or configuration.
- Expect a `->formatStateUsing()` function to be called for each value when a column holds multiple values, and to run before character limits, word limits, prefixes, and suffixes are applied; backed enums are exported as their backing values rather than their display labels, and export values are plain text, not rendered HTML.
- Expect export formatters, unlike text columns and entries, to also run for blank values, so a `->formatStateUsing()` function may return a fallback value; when the formatted value is still blank, limits, prefixes, and suffixes are skipped, and zero values are not considered blank.
- Expect multiple values in a column to be comma-separated by default; call `->listAsJson()` to list them as a JSON array instead.
- Name a `->counts()` column `{relationship}_count`, an `->exists()` column `{relationship}_exists`, and an aggregate column such as `->avg()` `{relationship}_avg_{field}`: the name must follow the convention Laravel uses for storing the result.
- Expect the export action to generate both CSV and XLSX formats by default and let the user choose between them in the notification; pass `ExportFormat` cases to `->formats()` on the action, or override `getFormats()` on the exporter to set the default formats of every action using it.
- Make the `getDownloadNotificationAction()` method of a custom `ExportFormatInterface` implementation link to a route that handles the custom format: Filament's built-in download route only resolves `ExportFormat::Csv` and `ExportFormat::Xlsx`.
- Open the OpenSpout `Writer` before passing it to `XlsxExportContentGenerator` and close it afterwards; expect `XlsxExportContentGenerator` not to apply the writer options, styles, custom row creation, or writer lifecycle hooks used when the queued XLSX file is generated.
- Expect `ExportAction` to export the table's currently filtered and sorted query when used with a table, and the model's default query otherwise; change it with `->modifyQueryUsing()` on the action or `modifyQuery()` on the exporter.
- Group any `orWhere()` conditions inside a `where()` callback when modifying the export query, so the query's other conditions still apply.
- Expect exports to use the disk from the configuration file (`local` by default, set with `FILESYSTEM_DISK`), falling back to `local` when the configured disk is `public` and a `local` disk exists, unless `->fileDisk('public')` is set explicitly.
- Use private storage for exports, such as a non-public `local` disk or `s3` with a private access policy: Filament's download authorization does not protect files exposed directly by the storage disk or web server.
- Delete created export files yourself when they should not be kept: Filament does not delete them, in case the exports need to be downloaded again later.
- Return from `->fileName()` or `getFileName()` a file name without the extension, relative to the export's `filament_exports/{export-id}` directory (nested paths such as `reports/products` are supported): an absolute path, or one that resolves outside this directory, throws an `InvalidArgumentException`.
- Bind a different owner model to `Illuminate\Contracts\Auth\Authenticatable` in a service provider's `register()` method when exports are not owned by `App\Models\User`, and pass its table name to `constrained()` on the `exports` table's `user_id` column when it uses a table other than `users`; when the application uses multiple authenticatable models, prefer a polymorphic user relationship, which the docs recommend even if only one model can own exports: replace that column with `morphs('user')` and call `Export::polymorphicUserRelationship()` in a service provider's `boot()` method.
- Expect each chunk (100 rows by default) to be processed in its own queued job; reduce `->chunkSize()` when exporting large CSV files runs into memory or timeout issues.
- Expect a comma delimiter by default; return a single character only from `getCsvDelimiter()`, otherwise an exception is thrown.
- Expect rows added in `configureXlsxWriterAfterOpen()` to appear above the header row and shift the exported table down; account for them in `setFreezeRow()` when also freezing rows in `configureXlsxWriterBeforeClose()`.
- Expect only one job at a time to be processed from each export, through the `WithoutOverlapping` middleware of the exporter's `getJobMiddleware()`.
- Expect by default only the user who started the export to download its files; defining an `ExportPolicy` replaces that check with the policy's `view()` method, so add the starter check to the policy to keep it.
- Expect a queued export started while a Filament panel is current to restore the originating panel and exporting user and recheck `canAccessPanel()` before preparation, each chunk, XLSX generation, and completion; users who do not implement `FilamentUser` are only allowed in the `local` environment.
- Expect the jobs of an export started in a tenant-aware panel with a current tenant to also restore that tenant, boot tenancy, and check with `canAccessTenant()` that the tenant still exists and the user can still access it; a denied check fails the job before processing, so it generates no further export files and sends no completion notification, but it does not delete files already generated or change download authorization.
- Expect an export started outside a Filament panel to receive neither the panel nor the tenant access check, and the restored context to cover the job handlers and the exporter callbacks they invoke, not custom exporter job middleware; use custom exporter job middleware for additional authorization checks during row processing.
- Expect the export system to perform no per-record authorization: all records matching the table query (or the model's full dataset outside a table) are exported without consulting Laravel policies, so a user allowed to trigger an export may receive records they could not view in the UI; restrict them by scoping the query with `->modifyQueryUsing()` or with global scopes on the model.
- Scope the export query when the application has per-record visibility rules, so users only receive records they are authorized to view.
- Expect CSV and XLSX files to hold data exactly as stored in the database, so values beginning with `=`, `+`, `-`, or `@` may run as formulas in spreadsheet software; make users aware of this risk, sanitize the values with `->formatStateUsing()` on each column, or opt in to the built-in protection with `->preventFormulaInjection()` on a column (or on every column through `ExportColumn::configureUsing()` in a service provider's `boot()` method, opting a column back out with `->preventFormulaInjection(false)`).
- Expect `->preventFormulaInjection()` to prefix with `'` every string beginning with `=`, `+`, `-`, `@`, a tab, a carriage return, or a byte order mark, to leave purely numeric strings such as `+42` or `-5` unchanged, and to protect the column's header in CSV and XLSX files too, including a label renamed in the export modal.
- Enable the formula injection protection only when exporting untrusted or user-submitted content, and only on columns where the transformation is acceptable: it is opt in and disabled by default because its single-quote prefix alters legitimate data (a phone number `+44 1234 567890` becomes `'+44 1234 567890`).

---

## Project Conventions

### Give every action trigger an icon

> Extends: [Overview](#overview)

Filament's built-in actions set only `tableIcon` and `groupedIcon`, so as page-header or table-header buttons they render without an icon. Register a plain icon once in a service provider's `boot()`, reusing the glyph Filament already uses for grouped and row rendering:

```php
CreateAction::configureUsing(fn (CreateAction $action) => $action->icon(Heroicon::Plus));
EditAction::configureUsing(fn (EditAction $action) => $action->icon(Heroicon::PencilSquare));
ViewAction::configureUsing(fn (ViewAction $action) => $action->icon(Heroicon::Eye));
DeleteAction::configureUsing(fn (DeleteAction $action) => $action->icon(Heroicon::Trash));
ForceDeleteAction::configureUsing(fn (ForceDeleteAction $action) => $action->icon(Heroicon::Trash));
RestoreAction::configureUsing(fn (RestoreAction $action) => $action->icon(Heroicon::ArrowUturnLeft));
```

- Never patch icons per call site. The registration also reaches subclasses such as a guarded `Delete{Name}Action extends DeleteAction`; the `*BulkAction` classes extend `BulkAction` and set their own icon.
- Give the shared back action `->icon(Heroicon::ArrowLeft)`; never build an iconless `Action::make()` to go back.
- Give a generic page-header `ActionGroup` rendered with `->button()` the row group's `->icon(Heroicon::Bars3)`, not Filament's default ellipsis; a purpose-specific group keeps its own icon (import and export use `Heroicon::ArrowDownTray`).

### Size modals on a three-step width ladder

> Extends:
>
> - [Modals](#modals)
> - [Filters: Filter layout](tables.md#filters-filter-layout)

Use exactly three values for `->modalWidth()` and `->filtersFormWidth()` app-wide:

- `Width::FourExtraLarge` — the baseline for create, edit, and view modals, the import and export modals, and filter forms.
- `Width::SixExtraLarge` — past three sections, when an entry needs real horizontal room (a long address, free-text notes), for an export modal whose column mapping uses more than one column, or for a wide filter set.
- `Width::Prose` — a modal holding one compact field, a confirmation modal without a form, or a filter form with one filter; the only width below the baseline.
- Never use `FiveExtraLarge` or `SevenExtraLarge`.
- Give a resource's `CreateAction`, `EditAction`, and `ViewAction` the same width; only a single-field edit modal narrows to `Width::Prose` while its `ViewAction` stays at the baseline.
- Check a nested resource's pages for an `->url()` override before assuming its actions open no modal to size.

### Place page header actions by resource pattern

> Extends: [Grouping actions](#grouping-actions)

Patterns are defined in `resources.md` → "Pick one of four resource shapes". `Delete{Name}Action` means the guarded class where a guard exists (see "Guard deletes that break relational integrity"), otherwise `DeleteAction`.

- Keep a page header to at most one ungrouped action (the shared back action, or `CreateAction` on a List or Manage page) plus one `ActionGroup`; a back action with exactly one other action stays ungrouped.
- Build the Edit-page group through one shared factory with two named constructors — plain (view and delete) and soft-deleting (view, restore, delete, force delete, in that order) — labelled in the app's language, `->button()`, `->icon(Heroicon::Bars3)`, instead of re-declaring the `ActionGroup` chain per page.
- Pattern A: the Manage page's `getHeaderActions()` returns `CreateAction::make()` with the form's `->modalWidth()`, plus the shared import/export group when the module has import and export.
- Pattern B: List → `CreateAction::make()`, plus the shared import/export group when the module has import and export; Create → the back action to the index; View → the back action and an ungrouped `EditAction::make()`; Edit → the back action and the Edit-page group.
- Patterns C and D: the same pages, with the back action returning to the parent record's relation tab and the parent key resolved from the parent record (create) or the record's foreign key (view, edit).

### Guard deletes that break relational integrity

> Extends:
>
> - [Delete action](#delete-action)
> - [Force-delete action](#force-delete-action)

Add a `Delete{Name}Action extends DeleteAction` only where a real business rule blocks deletion — typically a lookup table whose rows are referenced elsewhere. Never add an empty one to match sibling naming (for example when children `cascadeOnDelete()`); use `DeleteAction::make()`.

```php
class DeleteCategoryAction extends DeleteAction
{
    public static function getDefaultName(): ?string
    {
        return 'delete';
    }

    protected function setUp(): void
    {
        parent::setUp();

        $this->before(fn (DeleteAction $action, Category $record) => DeleteActionHelper::preventDeleteIfHasRelations(
            $action, $record, ReferenceHelper::isReferenced(...),
        ));
        // A reference created between the check and the delete would otherwise surface as a raw 500.
        $this->using(fn (Category $record): bool => DeleteActionHelper::deleteOrNotifyOnConstraintViolation($record));
    }
}
```

- Give each resource a `ReferenceHelper::isReferenced(Model): bool` listing the relations that block deletion; `preventDeleteIfHasRelations()` takes one callable or an array of them (any match blocks).
- Keep the `->using()` fallback on every guarded action that removes the row (a hard delete, or `ForceDelete{Name}Action extends ForceDeleteAction` on a soft-deleting model); a soft delete leaves the foreign key satisfied and needs only the `->before()` guard.
- Give a resource with a guarded delete either no bulk delete (`->toolbarActions([])`) or a `DeleteBulkAction` and `ForceDeleteBulkAction` with `->chunkSelectedRecords(100)` and an `->action()` that deletes only unreferenced rows through one shared helper and notifies once when any were skipped.
- Route every reference or existence check through one shared helper that calls `withTrashed()` only when the related model uses `SoftDeletes`: the `withTrashed()` query macro is registered only once a soft-deleting model is first queried, so an unconditional call throws `BadMethodCallException` in an isolated test or a fresh worker. Cover both branches in isolation.

### Block a delete in the layer that owns the rule

> Extends:
>
> - [Delete action](#delete-action)
> - [Force-delete action](#force-delete-action)
> - [Restore action](#restore-action)

- Another record points at this one (relational integrity) → the action layer: `Delete{Name}Action` with `->before()` and `->using()` as above, plus `ForceDelete{Name}Action extends ForceDeleteAction` guarding the permanent delete of a soft-deleting model.
- The record's own state forbids deleting it now (the active row of a group) → the model layer: a `static::deleting()` listener returning `false`, plus `->failureNotificationTitle()` and `->failureNotificationBody()` on the `DeleteAction` or `ForceDeleteAction`; no `->before()` or `->cancel()`, since the failure notification already fires when `delete()` returns a falsy value.
- The record's own state forbids restoring it (a newer row took its place) → the model layer: a `restoring` listener returning `false`, with the row and bulk restore actions built by one shared helper that takes only the module's reason and sets it as the failure notification text, so the listener stays the single source of the rule.

### Label every force-delete record action as a permanent delete

> Extends: [Force-delete action](#force-delete-action)

- Give every `ForceDeleteAction` used as a row or page action one app-wide `->label()` naming a permanent delete, set where the action is built (the shared Edit-page group, the shared row group, a module helper), never left to Filament's default label.
- Use the same label on a resource's row action and its Edit-page action; a module may extend it with its noun in a page header only.

### Authorize import and export explicitly

> Extends:
>
> - [Import action](#import-action)
> - [Export action](#export-action)

Filament checks no policy for an import or export and none for the rows an import writes, so a user allowed to start one could create, overwrite, or read records the rest of the UI refuses them.

- Call `->authorize('create', Post::class)` on every `ImportAction` and `->authorize('viewAny', Post::class)` on every `ExportAction`: Filament's automatic policy check covers only the built-in record actions.
- Give every importer a shared trait whose `beforeValidate{TraitName}()` hook authorizes each row again when the queued job runs it, before its cells are validated: the importing user, whom the job signs in, must still be able to open the panel and hold `update` on the record a row matches, or `create` when it matches none. The action is authorized only when the file is submitted, so without this a role holding Create:X but not Update:X overwrites existing records, and a permission or account taken away while the file waits in the queue still writes rows.
- Give a relation manager's importer one shared trait that checks, for each row when the job runs, that the owner record passed through `->options()` still exists and that the importing user may still `update` it; fail the row with that reason instead of letting the child's foreign key reject the insert as an unexplained system error.
- Bind Filament's `ImportCsv` and `ExportCsv` jobs in a service provider to subclasses that check the owner of the import or export when the job runs: report the chunk and mark it failed at once (`$this->fail()`, since a retry cannot succeed), with the record's key and the reason, when the owner account no longer exists, and refuse an export whose owner may no longer open the panel or no longer holds `viewAny` on the exporter's model, so the export's file holds no row. Filament resolves both jobs from the container, and an owner deleted while the job waited would otherwise reach the auth guard as `null`. An export started from an owner record's relation manager also names that record in its `->options()`, and its job requires that the record still exists and that the user may still `view` it.
- Add `beforeCreate()` or `beforeUpdate()` checks in the importer whenever the model's policy also reads a value the row sets.
- Scope a relation manager's import to its owner by passing the owner's key through the action's `->options()`; the CSV never names the owner.
- Hide a relation manager's import action while the relation manager is read-only, and keep its export action available (`->hidden(fn (RelationManager $livewire): bool => $livewire->isReadOnly())` on the import only): importing changes the owner's list, while every role that may view that list may export it. An explicit `->authorize()` replaces the relation manager's own read-only check, so each action states its own visibility.

### Import and export through one shared library

> Extends:
>
> - [Import action](#import-action)
> - [Export action](#export-action)

Every importer, exporter, and page `use`s one library of traits and helpers; a module supplies only its columns, `resolveRecord()`, and a few strings. Never restate shared logic per module.

- Map a unique-constraint violation that an importer hits on save after validation passed (a concurrent import or form saved the same key first) to a failed row: catch only `UniqueConstraintViolationException`, give the row the message the module's form race guard shows for that constraint, read from one constant of the module's validation helper, and rethrow a violation of an unmapped constraint and every other database error. Do it in one shared trait overriding `saveRecord()`, or in the shared trait that already wraps each row of an importer in its own savepoint.
- Use a semicolon CSV delimiter: `->csvDelimiter(';')` on the `ImportAction` and `getCsvDelimiter()` returning `';'` on every exporter through one shared trait; never `->csvDelimiter()` on an `ExportAction`, which has no effect on exports. Comma-dense text (place names, titles) then needs no quoting, and `;` is Excel's list separator in many non-US locales. Switch to a comma only when a spec needs comma interchange with an external system, and say why; XLSX is unaffected.
- Never use a tab delimiter: every `setDelimiter()` call of `ImportAction` is gated by `filled($delimiter)`, and `filled("\t")` is `false`, so an import silently falls back to a comma. This is source-confirmed; re-check it on each Filament upgrade.
- Send a localized three-outcome completion notification (all rows succeeded, some failed, all failed) through a shared trait per side, with the module's noun in the title and counts formatted in the app locale; on failure, point the body back to the original import file, since the failure file holds only the rejected rows plus an error column.
- Name export files `{prefix}-{export id}` through a shared trait instead of the default `export-{id}-{model}`; never put a record's personal identifier (an identity number, a name) in the file name.
- Auto-fit XLSX column widths through a shared trait that measures every cell (the header included) and sets each width to the widest value plus 2 characters of padding, clamped to 10–60 characters, in the writer-close hook. It applies to the XLSX file Filament's queued job writes for an XLSX export; a download taken before that job finishes, or after it failed, is built on demand without writer hooks and keeps default widths.
- Offer a "maximum rows" export option through one helper: a required integer field (minimum 1, default 100, maximum 100 000; a cleared field is refused, never read as "every row") for `getOptionsFormComponents()` and an `applyToQuery()` for the action's `->modifyQueryUsing()` that keeps the first N rows of the filtered, searched, and sorted table query. The table's sort, which Filament ends with the primary key, keeps the truncation deterministic.
- Build the page's import and export actions through one helper returning an `ActionGroup` (`Heroicon::ArrowDownTray`, `->button()`) that sets `->csvDelimiter(';')` and `->modalWidth(Width::FourExtraLarge)` on the import and the same width on the export unless the caller passes a wider one.
- Name both downloadable files after an importer-supplied slug instead of the importer class:
    - Failure CSV: return a custom downloader from the importer's `getFailedRowsDownloader()` through a shared trait, reusing `CsvImportFailureContentGenerator` with `;` and the slug. Never rebind Filament's downloader in the container.
    - Example CSV: Filament names the file after the importer class, so the shared `ImportAction` subclass takes the closure of Filament's own `downloadExample` modal action in `setUp()` (`getActionFunction()`) and wraps it: Filament still writes the content, with the delimiter set by `->csvDelimiter()`, and the wrapper only replaces the response's `Content-Disposition` file name with the slug. Never copy the vendor closure; throw when Filament stops registering that action.
- Read uploads through one `ImportAction` subclass whose `detectCsvEncoding()` returns `UTF-8` when the whole file is valid UTF-8 and `Windows-1252` otherwise, and make the action-group helper accept only that class. Filament's guess tries Shift-JIS, EUC-KR, and ISO-8859-1 on the first 20 lines and decodes a Windows-1252 file wrongly without failing a row. This overrides a protected method; re-check it on each Filament upgrade.
- Prune `imports` and `exports` rows and export files older than 90 days with one scheduled command run daily under `->withoutOverlapping()`, removing export directories whose row is already gone; Filament never prunes them.

### Neutralize formulas in every import and export file, and undo it on import

> Extends:
>
> - [Import action](#import-action)
> - [Export action](#export-action)

Every exported value and every failed row is operator-typed content, so a cell starting with `=`, `+`, `-`, or `@` could run as a formula once a spreadsheet opens the file; the protection stays on everywhere, and the import reverses it so a file still round-trips.

- Turn the protection on once in a service provider's `boot()`: `Importer::preventFormulaInjection()` and `ExportColumn::configureUsing(fn (ExportColumn $column) => $column->preventFormulaInjection())`; never per column.
- Undo the escape on every import column in the same place: `ImportColumn::configureUsing()` with a `->castStateUsing()` closure that removes a leading `'` before `=`, `+`, `-`, `@`, a tab, or a carriage return, after cleaning invisible characters the way text fields do (`forms.md` → "Trim typed text in every text field"). A column's own `->castStateUsing()` replaces it, so keep those to enum and boolean normalizers, which apply the global closure before matching, and to the multi-line variant a column filling a `Textarea` uses (`forms.md` → "Trim typed text in every text field"), which applies the same unescape.
- Write every XLSX value as a text cell, never a formula, after removing the same `'`: a text cell is never evaluated, so the escape would only show as a stray apostrophe.

### Guide the operator through one filling-guide section

> Extends: [Import action](#import-action)

- Return one shared filling-guide `Section` from every importer's `getOptionsFormComponents()`, built by `ImportGuideHelper::make(static::getColumns(), notes: [...], numericColumns: [...])`; the modal holds no other format callout.
- Give the section a heading, a one-sentence `->description()` asking the operator to read it before filling in the file, `->icon(Heroicon::InformationCircle)` without `->iconColor()`, and `->collapsible()->collapsed()`: the header stays visible while collapsed. The guide informs rather than warns, so its icon matches the plain information hint under a form field.
- Open the body with the CSV format, the `;` delimiter in bold, and an inline link to the example file: a clone of the mounted import action's `downloadExample` modal action with `->icon(null)`, so the file name and delimiter keep one source.
- Then tell the operator to set each column's type in the spreadsheet's text-import dialog: text values are quoted, numeric values are not.
- List one entry per column: header (`getExampleHeader()`), required (`isMappingRequired()`), type, the module's note, and the first example, quoted for text. Never evaluate `getDataValidationRules()` while the modal renders: rule closures taking `$data` or `$options` have no importer to resolve from.
- Mark every column as text unless the importer lists it in `numericColumns`; only a whole number that is calculated with (an amount, a count, a duration) is numeric, while an identifier made of digits, a date, a year, and a decimal value stay text: a spreadsheet whose locale uses a decimal comma reads the point as a thousands separator.
- Write a note only where the header, the required badge, the type, and the example do not show the rule (a format, a reference and the values its resolver accepts, a condition that requires or clears the cell, a value filled in automatically, a date order, uniqueness, the create-or-update match key), reusing the wording of the module's validation messages.
- Note only a rule the column's own `->rules()` or the importer's hooks enforce: a shared validation-messages array also holds messages for rules only the form runs.
- Write an enum column's note with `ImportGuideHelper::enumNote(<Enum>::class)`, which joins every case label in declaration order; only for a column that accepts a subset of the cases, pass those cases to the helper's subset variant or list the labels by hand.
- On a create-or-update match column, write only the match-key note when its unique rule has the key's scope, since a matching row updates instead of failing; write both when the unique rule is wider than the key.
- Render the body through one Blade view: a table from the `md` breakpoint up and one card per column below it (label, then badges on their own line, `p-4`), so the modal never scrolls sideways; wrap each table badge in `w-max`, since a badge truncates its label and the auto table layout squeezes the cell.

### Name every import column once

> Extends: [Import action](#import-action)

- Give every `ImportColumn` the same text in `->label()`, `->exampleHeader()`, and `->validationAttribute()`, so the column-mapping form, the example file, the filling guide, and every row error name the column alike.
- Give every `ImportColumn` at least one `->example()` written the way an operator types it (an enum label, a `Y-m-d` date, a natural reference value), since the example file and the filling guide are built from it.
- Reuse that text as the export column's label (see "Export a CSV that imports again unchanged").

### Accept enum labels and codes in import columns

> Extends: [Import action](#import-action)

Operators work from labels and scripts from codes, and an export formatted with labels must import again. `->enum()` accepts backing values only, so validate enum columns with one shared rule class (`app/Rules/RecognisedEnumValue.php`) in its place; it keeps the official guarantee that a value matching no case fails the row and never reaches the model's cast:

```php
ImportColumn::make('status')
    ->rules(['required', new RecognisedEnumValue(Status::class)])
    ->castStateUsing(RecognisedEnumValue::normalizer(Status::class))
    ->example(Status::Published->getLabel()),

ExportColumnHelper::enum('status', 'Status'),
```

- Match case-insensitively with whitespace runs collapsed, and otherwise exactly: a near miss is a failed row, never a nearest-match guess.
- Keep `normalizer()` unable to throw, so an unrecognised value passes through for `->rules()` to reject with a message; never `->castStateUsing(fn ($state) => Status::from($state))`.
- List the accepted labels in the rule's message through `:attribute`; add no per-column message.
- Validate boolean columns the same way, through one shared boolean rule and normalizer accepting the `true`/`false` code or its label in the app's language.
- Cover each rule in one `tests/Unit/Rules/` file against every enum it is used with, asserting each case resolves to itself from both spellings; keep an "unknown value → failed row" and a "label accepted → stored as code" case in each importer's test.

### Mirror the create form in every importer

> Extends: [Import action](#import-action)

- Give a row the outcome the form gives the same values: stored with the same attributes, or rejected on the same fields with the same message text.
- Keep the form's messages in one constant, field → rule → text, in `{Resource}/Helpers/ValidationHelper.php`; pass each field's entry to `->validationMessages()` and return the whole constant from the importer's form-messages hook of the shared messages trait. Add an importer-only message only for a CSV-only rule.
- Write each visibility predicate, and each rule built from another field's value, as a helper method taking the raw state (enum case or backing value), so the form calls it with `$get('status')` and the importer's `->rules(fn (array $data) => [...])` with `$data['status'] ?? null`.
- Require a conditional column with `required` or `nullable` from that predicate, not `required_if`, so its message key matches the form's `->required(fn ...)`.
- Null the cells of fields the form hides for the row before validation, through the helper the form's pages call in `mutateFormDataBeforeCreate()` and `mutateFormDataBeforeSave()`.
- Put a rule that reads the database into the column's `->rules()` closure when its arguments are known before validation (the owner from `array $options`, the matched record from `?Post $record` for `->ignore()`), so a row reports all its errors at once and per field. Replay it after fill only when it needs a value resolved there.
- Differ from the form only where CSV text forces it: references by natural value resolved without guessing, one shared date rule set (`date_format:Y-m-d`, `date`, and the earliest-date rule the date picker also applies) spread into every date column, `bail` before a scientific-notation guard on long numbers, label-or-code enum cells, a spec-defined policy in place of a confirmation modal, and conflicts between rows of one file.
- Keep form defaults out of the importer: a blank optional cell stays `null`.

### Export a CSV that imports again unchanged

> Extends: [Export action](#export-action)

- Export every import column under the importer's label, in the importer's order, in the format the importer accepts: enum labels, `Y-m-d` dates, the importer's boolean labels and list separator, and a unique natural value for each reference, building date, enum, and boolean columns through one shared export-column helper.
- Place an informative column the importer does not map right after the column it derives from, or first when it derives from none.
- Rely on "Neutralize formulas in every import and export file, and undo it on import" for formula characters; add no per-column escape.
