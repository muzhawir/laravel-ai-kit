---
name: testing
description: "Rules for testing resources, tables, schemas, actions, notifications, imports, and exports."
paths:
    - "tests/Feature/Filament/**/*Test.php"
references:
    - https://filamentphp.com/docs/5.x/testing/overview.md
    - https://filamentphp.com/docs/5.x/testing/testing-resources.md
    - https://filamentphp.com/docs/5.x/testing/testing-tables.md
    - https://filamentphp.com/docs/5.x/testing/testing-schemas.md
    - https://filamentphp.com/docs/5.x/testing/testing-actions.md
    - https://filamentphp.com/docs/5.x/testing/testing-notifications.md
    - https://filamentphp.com/docs/5.x/testing/testing-imports.md
    - https://filamentphp.com/docs/5.x/testing/testing-exports.md
---

# Testing

## Overview

> References: https://filamentphp.com/docs/5.x/testing/overview.md

- Pass to `livewire()` (or `Livewire::test()` in PHPUnit) only Livewire components, such as panel pages (including the page classes in a resource's `Pages` directory), relation managers, and widgets; classes such as resource classes, schema components, and actions interact with Livewire but are not Livewire components themselves; they can still be tested, for example, by calling their methods and asserting with the Pest expectation API.

## Testing resources

> References: https://filamentphp.com/docs/5.x/testing/testing-resources.md

- Import `Filament\Actions\Testing\TestAction`.
- Authenticate as a user before testing resource pages: call `$this->actingAs()` in the `setUp()` of your `TestCase`, or `actingAs()` in a Pest `beforeEach()` at the top of the test file.
- Pass the `ownerRecord` (the record of the resource the relation manager is inside) and the `pageClass` (the class of the page it is on) when testing a relation manager as a Livewire component.
- Test an action from `getFormActions()` on a create or edit page with `->schemaComponent()` targeting the `form-actions` key in the `content` schema: `TestAction::make('<name>')->schemaComponent('form-actions', schema: 'content')`.
- Set the current panel manually with `Filament::setCurrentPanel()` (in `setUp()` or at the start of a test) when testing a non-default panel without making a request, as when testing a Livewire component: Filament usually sets it in a middleware when the panel is accessed through a request.
- Call `Filament::bootCurrentPanel()` after `Filament::setTenant()` (and `Filament::setCurrentPanel()`) when testing resources in a multi-tenant panel that needs tenant scopes and model event listeners applied.

## Testing tables

> References: https://filamentphp.com/docs/5.x/testing/testing-tables.md

- Expect `->assertCanSeeTableRecords()` to check only the records on the first page when the table uses pagination; call `->call('gotoPage', 2)` to switch page.
- Call `->loadTable()` before `->assertCanSeeTableRecords()` when the table uses `->lazyLoaded()`.
- Expect `->assertCanRenderTableColumn()` to check that the column's HTML is present in the table, and `->assertCanNotRenderTableColumn()` to check that the column's HTML is not shown by default in the present table.
- Sort the expected records with `->orderBy()` on a database query instead of `->sortBy()` on a collection of models before asserting sorted order: Filament tables sort with a SQL `order` statement, and database drivers can sort differently from each other and from PHP.
- Expect `->assertTableColumnEnabled()` and `->assertTableColumnDisabled()` to check only a column's disabled state for a record, including any editable column authorization, not its visibility, validation, or whether an update is saved.
- Expect `->assertTableColumnSummarySet()` to normalize the expected and actual values: `123.12` counts as equal to `"123.12"`, and `['Fred', 'Jim']` as equal to `['Jim', 'Fred']`.
- Keep each summarizer ID, passed to the summarizer's `make()`, unique between the summarizers of its column, since `->assertTableColumnSummarySet()` takes the column name, the summarizer ID, and the expected value.
- Pass `isCurrentPaginationPageOnly: true` to `->assertTableColumnSummarySet()` to test a summary calculated for only the current pagination page.
- Pass a range summarizer's expected value as a tuple-style `[$minimum, $maximum]` array.
- Expect only the columns toggled on by default to be rendered and testable; call `->toggleAllTableColumns()` to toggle every column on, or `->toggleAllTableColumns(false)` to toggle every column off.

## Testing schemas

> References: https://filamentphp.com/docs/5.x/testing/testing-schemas.md

- Import `Filament\Schemas\Components\Section`.
- Pass a schema's name to target that specific schema on a Livewire component with multiple schemas: as the second argument of `->fillForm()`, `->assertSchemaStateSet()`, `->assertHasFormErrors()`, `->assertHasNoFormErrors()`, `->assertFormFieldExists()`, `->assertFormFieldVisible()`, `->assertFormFieldHidden()`, `->assertFormFieldEnabled()`, `->assertFormFieldDisabled()`, `->assertSchemaComponentVisible()`, and `->assertSchemaComponentHidden()`; as the argument of `->assertSchemaExists()`; or as the `schema` parameter of the wizard helpers.
- Return an array from a function passed to `->assertSchemaStateSet()` when Filament must continue to assert the schema state after the function has run.
- Give a schema component a `->key()` before testing it with `->assertSchemaComponentExists()`, `->assertSchemaComponentDoesNotExist()`, `->assertSchemaComponentVisible()`, or `->assertSchemaComponentHidden()`: components do not have names, so these methods find them by the key the developer provided.
- Call `Repeater::fake()` to give repeater items predictable numeric keys instead of UUIDs when asserting their state, and call the function it returns after the test to restore normal key generation.
- Call a repeater action with `->callAction()` and `TestAction::make('<name>')->schemaComponent('<repeater>')`; to interact with an action on a particular repeater item, pass the `item` argument with that item's key in `->arguments()`, and when the repeater reads from a relationship, form that key by prefixing the related record's ID (key) with `record-`.
- Call `Builder::fake()` to give builder blocks predictable numeric keys instead of UUIDs when asserting their state, and call the function it returns after the test to restore normal key generation.
- Call `->assertWizardCurrentStep()` after `->goToWizardStep()` to ensure the wizard is on the desired step without validation errors from the previous one.

## Testing actions

> References: https://filamentphp.com/docs/5.x/testing/testing-actions.md

- Import `Filament\Actions\Testing\TestAction`, `Filament\Actions\Action`.
- Test a table action by passing `TestAction::make('<name>')->table($record)` in place of the action name to any testing method; for a header action, call `->table()` without a record.
- Expect `->assertTableRecordActionsExistInOrder()` to check record actions, including actions inside groups, but not header or bulk actions, and to pass when other record actions appear before, between, or after the ones you list.
- Call `->selectTableRecords()` with the records to select first, then specify the bulk action with `TestAction::make('<name>')->table()->bulk()`.
- Test an action that belongs to a schema component, such as one in the `->belowContent()` of an infolist entry, by passing `TestAction::make('<name>')->schemaComponent('<key>')` in place of the action name.
- Pass an array of `TestAction` objects, in order, when the action belongs to a component in another action's `->schema()`, such as the `->belowContent()` of a form field in an action modal.
- Mount the action with `->mountAction()` instead of calling it, which closes the modal, before asserting the modal content with `->assertMountedActionModalSee()`, `->assertMountedActionModalDontSee()`, `->assertMountedActionModalSeeHtml()`, or `->assertMountedActionModalDontSeeHtml()`.
- Test action arguments by passing `TestAction::make('<name>')->arguments([...])` in place of the action name.
- Add an `#[ActionName]` attribute (`Filament\Actions\ActionName`), holding the same name you would use in your tests, to your own action class with a `make()` method before using its class name in tests: otherwise Filament can discover the action's name only by running `make()`, which is not efficient.
- Add a static `getDefaultName()` method to an action class that extends `Action` to use its class name in tests: Filament uses it to discover the action's name, and it also lets the name be omitted from `make()`.

## Testing notifications

> References: https://filamentphp.com/docs/5.x/testing/testing-notifications.md

- Import `Filament\Notifications\Notification`.
- Use `->assertNotified()` on a Livewire test, `Notification::assertNotified()`, or the `Filament\Notifications\Testing\assertNotified()` function to check that a notification was sent using the session; pass a notification title to check for that title, or a `Notification::make()` object to check that the exact notification was sent, and use `->assertNotNotified()` with no argument or the same arguments to check that a notification was not sent.

## Testing imports

> References: https://filamentphp.com/docs/5.x/testing/testing-imports.md

- Expect your importer's `test()` method, such as `PostImporter::test()`, to return a `Filament\Actions\Testing\TestableImport` that runs your importer, including column mapping, casting, validation, lifecycle hooks, and saving records and relationships, without uploading a CSV or dispatching import jobs.
- Expect `->assertImported()` to check only that the importer completed without an exception and resolved a record, not that it persisted to the database, since your importer may customize `->saveRecord()`; use `->getRecord()` with model or database assertions to check the saved values.
- Expect the importer's `test()` helper to run your importer's database writes and other side effects without rolling them back, even when a row fails: use your normal database isolation for tests, and test queued processing and completion notifications separately.
- Expect each importer column to be mapped by default to a row key with the same name; an explicit `columnMap` replaces the default map entirely and leaves omitted columns unmapped, and `options` control only the behavior you implement in your importer.
- Pass an explicit `columnMap` without a column to test a file that omits that column: the default map includes every declared column, not just the keys present in the row, and omitting a row value alone does not remove the column's validation rules.
- Test column-mapping and options-form requirements, such as `->requiredMapping()`, through the import action: `TestableImport` does not validate the column mapping or options forms, or apply options-form defaults.
- Pass your own `Import` model to `test(import: $import)` when your importer needs a particular import or associated user, associate its user with `$import->user()->associate($user)`, and authenticate explicitly with `$this->actingAs($user)` when needed: the helper creates an unsaved `Import` model by default and does not associate a user or change authentication for you.
- Give your supplied `Import` model a key appropriate to your application, or persist it when a database record is required, when your importer uses the import ID: the helper does not generate an ID. Use the same import ID for rows from one import and different IDs when testing isolation between imports.
- Use `->assertSkipped()` when your importer's `->resolveRecord()` returns `null`; a skipped row completes without an exception and has no record, and is neither a validation error nor a deliberate row failure.
- Expect `->assertHasErrors()` and `->assertHasNoErrors()` to check validation errors, including those raised by lifecycle hooks: without arguments, for any validation errors or none, and with a field list or a field-to-rule map to check only the specified fields or rules; pass rule names without parameters, such as `'min'`, since rule parameters are not compared.
- Assert column validation by importer column names, not CSV headers or display labels: assert `'price'` even when it is mapped to `'Unit price'`.
- Assert the field keys or exact messages of exceptions created with `ValidationException::withMessages()`, which have no failed-rule metadata, and check that such a field has no errors with a field-only `->assertHasNoErrors(['custom'])`, since a rule-qualified negative assertion may pass despite a message on that field.
- Expect `->assertHasRowFailure()` without a message to check for any deliberate row failure (a `RowImportFailedException`) and with a message to check an exact match; use `->assertHasNoRowFailure()` to check that none occurred.
- Expect `->assertHasNoErrors()` to check only validation and `->assertHasNoRowFailure()` only deliberate failures; neither establishes an imported outcome, so use `->assertImported()` for that. Unexpected exceptions propagate to your test.
- Check saved relationships with model assertions, and also test your relationship resolver's behavior for missing relationships, whether it rejects the row or creates a related record; check other hook side effects with Laravel's fakes or database assertions, such as the record ID passed to a dispatched job.
- Upload the file with `->fillForm()` before setting `columnMap`, so the form can read the headers and build its mapping fields; `->fillForm()` preserves the other form defaults.
- Expect `->assertDispatched()` to check for at least one request for the importer, optionally matching a callback that receives the `Import` model, the column map, and the options merged from the action and form, and `->assertDispatchedTimes()` its exact count, defaulting to one; use `->assertNothingDispatched()` after invalid form data or rejected authorization.
- Use `->assertNotDispatched()` to check that a particular importer was not dispatched while allowing other importers; it accepts the same optional callback as `->assertDispatched()` and fails if any import matches.
- Expect a missing `->requiredMapping()` column to raise form errors (`columnMap.<column>`), not row validation errors: assert them with `->assertHasFormErrors()`, then `->assertNothingDispatched()`.
- Test submission-time authorization by mounting and filling a valid form while authorized, revoking permission, and invoking `->call('callMountedAction')` before asserting that nothing was dispatched: visibility checks alone do not prove that submission is rejected.
- Expect `ImportAction::fake()` to still read the file, validate the form, and persist an `Import` record, but not run import jobs, process rows, emit `ImportStarted` or `ImportCompleted`, or send completion notifications; it does not globally fake Laravel's bus or events, so unrelated jobs and events, and your action hooks, still run. Use your importer's `test()` method separately to test row behavior.
- Expect `ImportAction::fake()` to intercept only dispatch through Filament's `ImportDispatcher`: when your custom action dispatches jobs directly, use Laravel's bus or queue fakes to test that workflow. Keep separate tests for completion listeners and unfaked integration tests for worker processing and failed-row downloads.

## Testing exports

> References: https://filamentphp.com/docs/5.x/testing/testing-exports.md

- Import `Filament\Actions\Exports\Models\Export`, `Filament\Actions\Testing\TestAction`.
- Expect `->export()` on the `Filament\Actions\Testing\TestableExport` returned by your exporter's `test()` to call your real exporter, including state and formatting callbacks, and return its array unchanged: the standard exporter returns positional values in `columnMap` order, not values keyed by column names or labels. Exceptions propagate to your test.
- Expect an omitted or `null` `columnMap` to select the visible, default-enabled columns with their labels in declaration order, an explicit map to select exactly those columns, including hidden or default-disabled columns, and `[]` to select none; test action-specific selection, such as `->columnMapping(false)` or table column visibility, through the action, since the helper does not reproduce it.
- Set up authentication yourself when needed, and pass the map and options explicitly rather than relying on values stored on the export model: the helper uses an unsaved `Export` model unless you pass one as the `export` argument, and it does not save either model or authenticate as the export's owner.
- Pass every option explicitly, including those the options form defaults: options pass through unchanged, and the helper does not apply options-form defaults or validation.
- Prepare the record yourself before `->export()`, loading relationships and aggregates and matching any relationship scopes used by the exporter: the helper does not call `->modifyQuery()`, eager-load relationships, or prepare aggregates from columns such as `ExportColumn::make('posts_count')->counts('posts')`.
- Call `test()` again to create a fresh helper after changing a saved record or loading more attributes after exporting it, since columns cache record state; callbacks and Eloquent lazy loading may still issue queries.
- Call `ExportAction::fake()` before calling the action, then assert on the returned fake that an export was dispatched; set up the page's normal panel, tenant, and authentication context in these tests.
- Call `ExportAction::fake()` or `ExportBulkAction::fake()` (either captures both action types) once before all the actions you want to assert together, since calling either `fake()` method resets the recorded exports.
- Expect `->assertDispatchedTimes()` to check the exact count, defaulting to `1`; use `->assertNothingDispatched()` after a rejected submission.
- Use `->assertNotDispatched()` to check that a particular exporter was not dispatched while allowing other exporters; it accepts the same optional callback as `->assertDispatched()` and fails if any export matches.
- Return `true` from a callback passed to `->assertDispatched()` for a match, or `false` to try another export; it receives the saved `Export`, a fresh query builder, the column map, the merged options, the formats, and the selected record IDs, in that order.
- Set `isEnabled` to `false` for every other default-enabled column when passing a partial `columnMap` in `->callAction(data: ...)`: a partial map does not replace the whole mapping. Form defaults and validation run normally, and submitted options override keys from the action's static `->options()`.
- Expect the callback's query to include table filters, search, ordering, the exporter's `->modifyQuery()`, and the action's `->modifyQueryUsing()`; the fake deserializes a fresh builder for each callback without executing it or preparing relationships and aggregates, `->pluck()` executes it against your test database, and changing the builder does not affect later assertions. The action itself still queries and counts records during preparation.
- Never assume the query is restricted to the bulk selection: selected IDs are captured separately from the base query, and non-bulk exports pass `null` for them. Scope the query to records the user may access, since the fake does not add per-record authorization.
- Expect the action under the fake to still persist an `Export`, enforce row limits, delete its existing export directory, and run configuration callbacks, action hooks, and model events: use your normal test database and Laravel's `Storage::fake()` on the configured export disk to isolate storage cleanup. Started notifications follow the action's queue configuration, and unrelated jobs and listeners are not faked.
- Expect the fake to intercept only dispatch through Filament's `ExportDispatcher`: when your custom action dispatches jobs directly, use Laravel's bus or queue fakes to test that workflow.
- Keep separate unfaked integration tests for worker processing, CSV/XLSX contents, and downloads, since the fake does not process rows, generate files, complete exports, or send completion notifications; use your exporter's `test()` method for row values, including any formula injection protection configured on your columns.

---

## Project Conventions

### Test widgets through their class

> Extends:
>
> - [Overview](#overview)
> - [Stats overview widgets](widgets.md#stats-overview-widgets)

- Mount a widget directly with its parameters (`livewire(PostStatsWidget::class, ['card' => $card])->assertSee(...)`) and assert its output, not through the host page.
- Test gating from both sides: mounting is refused with `->assertForbidden()` for an actor without access, and a widget mounted while access held is refused on its next request (`->call('$refresh')->assertForbidden()`) once access is revoked.

### Sign in through one shared resource-ability helper

> Extends: [Testing resources](#testing-resources)

- Sign in every resource test through one shared helper in `tests/Pest.php` that creates every policy ability permission (`ViewAny`, `View`, `Create`, `Update`, `Delete`, `DeleteAny`, `Restore`, `ForceDelete`, `ForceDeleteAny`, `RestoreAny`, `Replicate`, `Reorder`) for the models the test names, grants them through one role to a factory-made user, and calls `actingAs()`; call it in the file's `beforeEach()` with only the models the test touches (`['Post', 'Category']`).
- Test a denial by signing in a fresh user whose role is synced with every permission of the model except the one under test (`Permission::where('name', 'like', '%:Post')->where('name', '!=', 'Create:Post')`), never by skipping the sign-in.
- Build roles by hand only when the policy applies per-record rules beyond permissions (a user model protecting its own administrators).

### Group tests by the subject they cover

> Extends: [Testing resources](#testing-resources)

Name every top-level `describe()` after the subject its tests cover: a class, a `Class::method`, a page, or a constraint. A resource test groups its tests by the Filament surface they drive, in this order:

1. `Testing Resources` — pages: every page mounts (`->assertSuccessful()`, or `->assertOk()` on Create, Edit, and View), View and Edit prefill with `->assertSchemaStateSet([...])`, and page-level access or visibility.
2. `Testing Tables` — columns, record visibility, search, sort, filters, and the empty state.
3. `Testing Schemas` — form and infolist behavior: validation rules, conditional visibility, reactive clearing, option lists, and infolist entries. A validation test asserts only `->assertHasFormErrors()` and `->assertHasNoFormErrors()`, with one `it()` per rule or tight group and no database assertions.
4. `Testing Actions` — create, edit, delete, and custom actions really change state (`assertDatabaseHas()`, `assertModelMissing()`, `assertModelExists()`); an action's guards in nested `describe()` blocks; per-record authorization asserted against the policy (`expect($user->can('update', $post))->toBeFalse()`).
5. `Testing Notifications` — notifications beyond the happy path (see "Assert meaningful notifications exactly").

- Omit a block that has nothing in it, and keep the five names unchanged so every resource test reads the same way.
- Put a test that drives no Filament surface, such as a database constraint, a model invariant, an observer, or a factory state, in the test file that mirrors its class, not in the resource test; move such a group out when touching the file.
- Use the same blocks for page-based resources and relation managers, driving `->fillForm([...])->call('create')` or `->call('save')` instead of a modal.

### Cover every configured rule, guard, and feature

> Extends: [Testing resources](#testing-resources)

The blocks are a floor: touching a resource's test, to restructure it or because the resource changed, means auditing the resource and adding an `it()` for every untested rule, guard, and feature.

- Form: every `->required()`, `->maxLength()`, `->minValue()`, `->maxValue()`, `->numeric()`, `->integer()`, `->unique()`, `->email()`, `->tel()`, cross-field date rule, and `->rules([...])` entry, one `it()` per rule or tight group.
- Custom rule classes: a scoped-unique rule gets the matrix — same-scope rejection on create, cross-scope acceptance, keeping its own value on edit, and rejection against a soft-deleted sibling when it queries `withTrashed()`. A database unique index or `CHECK` enforcing the same invariant gets a direct test too.
- Conditional visibility and reactive clearing: both states of `->visible()` or `->hidden()`, and the field a `->live()` plus `->afterStateUpdated()` clears or recomputes.
- Enum-backed `Radio` and `Select` fields reject an out-of-enum value.
- Nested resources take the parent key from the parent record on create, and ignore a tampered payload value.
- Tables: a search test per `->searchable()`, a filter test per `SelectFilter`, `TernaryFilter`, and `TrashedFilter`, a sort test for the primary sortable column, and for soft deletes: hidden by default, revealed by the trashed filter, `restore`, and `forceDelete`.
- Guards, observers, boot logic, and helpers: delete guards, observer cascades, unique-constraint-to-notification mapping, and single-active-record and per-parent-limit guards, each in a nested `describe()` of the block it drives, or in the test file of its class when it drives no Filament surface.
- Skip what Filament guarantees, never re-test an identical rule and message on a second field, and never pad `Testing Notifications` with happy-path `->assertNotified()` calls.

### Load a lazy table before every record assertion

> Extends: [Testing tables](#testing-tables)

An unloaded lazy table renders no rows, so `->assertCanNotSeeTableRecords()` and other negative record assertions pass without testing anything.

- Call `->call('loadTable')` (what `->loadTable()` runs) before every record assertion on a `->lazyLoaded()` table, `->assertCanNotSeeTableRecords()` included, not only before `->assertCanSeeTableRecords()`.

### Assert per-record action visibility only where one row answers

> Extends: [Testing actions](#testing-actions)

- Expect `->callAction(TestAction::make('edit')->table($post))` to reach `$post` even inside an `ActionGroup`.
- Never rely on `->assertActionVisible()`, `->assertActionHidden()`, or `->assertActionExists()` with `->table($post)` for a grouped row action on a List page while several rows render and visibility differs per record: build the test so a single row renders, or decide visibility by a role permission instead of the record.
- Assert per-record authorization against the policy (`expect($user->can('update', $post))->toBeFalse()`) and row visibility with the table-record assertions; a record-less `->assertActionHidden()` on an Edit or View page is reliable.

### Assert meaningful notifications exactly

> Extends: [Testing notifications](#testing-notifications)

- Chain a bare `->assertNotified()` beside the database assertion of a happy-path action test when useful; it is not a duplicate.
- Keep `Testing Notifications` for notifications with meaning of their own — a `danger` guard, a custom title or body, `->assertNotNotified()` after a halt — and assert the full `Notification::make()->danger()->title('…')->body('…')` so a copy change fails the test.
- Test a resource `ValidationHelper`'s constraint-to-message mapping in that resource's `Testing Notifications` block, one `it()` per constraint plus the fallback.

### Test importers and exporters in a companion file

> Extends:
>
> - [Testing imports](#testing-imports)
> - [Testing exports](#testing-exports)

Put importer and exporter tests in `{Name}ImportExportTest.php` beside the resource test, with `describe()` blocks named `{Name}Importer` and `{Name}Exporter`, testing the classes directly. Shared wiring is proven once, in one reference module.

- Importer: columns (name, label, example header); row behavior through `{Name}Importer::test()` — a create (`->assertImported()` plus a database assertion), a create-or-update (re-import the same key and assert the one record holding it changed), and each module-specific failure by field and rule (`->assertHasErrors(['code' => 'regex'])`, `->assertHasRowFailure('…')`); the download file names; the filling guide, through `->mountAction('import')->assertMountedActionModalSee([...])` (a plain `->assertSee()` after `->mountAction()` misses the modal HTML).
- Test a row that depends on the rows above it in the same file through one `{Name}Importer::test()` instance, with one `->import()` call per row: the helper builds the importer once and reuses it, as the import job does for the rows of one chunk.
- Add a per-module run of Filament's import job only when a row can fail through an exception other than a validation error or `RowImportFailedException` (an observer, a model invariant, a unique index without a matching validation rule), and say why in a test comment: `TestableImport` rethrows such an exception, while the job logs the row as failed and continues the chunk. Replace any other per-module job run with `{Name}Importer::test()` when the file is touched.
- Exporter: columns (name, label, `->formatStateUsing()` for an enum column) and the `{prefix}-{id}` file name.
- Prove shared wiring once, in the reference module only: one import-job round trip showing failed rows are persisted and counted, the failure-CSV download route, the example-CSV action, the row-limit truthiness matrix, and the XLSX auto-fit widths through the queued job and a real CSV-and-XLSX `->callAction('export')`.
- Keep in the resource test's `Testing Actions`: `->assertActionExists('import')` and `'export'`, and export option effects (`->callAction('export', data: ['max_rows' => 2])` → the newest `exports` row's `total_rows`).

### Pin each exporter's and importer's metadata per module

> Extends: [Testing exports](#testing-exports)

- Assert in every `{Name}ImportExportTest.php` the exporter's CSV delimiter (`expect(PostExporter::getCsvDelimiter())->toBe(';')`), the importer's and exporter's three-outcome completion notification bodies (all succeeded, some failed, all failed), and each importer column's example header.

### Prove import parity and export round trips per module

> Extends:
>
> - [Testing imports](#testing-imports)
> - [Testing exports](#testing-exports)

- Compare every importer with its form through one shared parity helper. It runs a row through `{Name}Importer::test()` and through the form submission (a page's `->fillForm()->call('create')`, or `->callAction()` for a modal) in separate rolled-back transactions, and asserts the same rejected fields, message text, and stored attributes. Write each row as an operator writes the CSV (enum labels, natural reference values) and derive the form state from the import columns' own casting.
- Give each importer a parity case for:
    - every required field left blank;
    - every length or numeric bound crossed;
    - every enum with an unknown value;
    - both states of every visibility or conditional requirement;
    - every cross-field rule;
    - every rule that reads the database;
    - every model invariant, compared as a refused create (the form's danger notification and the importer's row failure carry the same text);
    - one full valid row;
    - an update case per branch for a create-or-update importer.
- Compare a field the importer rejects through a CSV-only rule by field only, and test that rule's message outside the parity cases.
- Prove the export with the files Filament's export jobs write on a faked disk, read back like an upload and mapped by the import modal's header guesses. A create-only importer copies every exported record into another owner with identical attributes. A create-or-update importer changes nothing on re-import and recreates deleted records identically. Cover every branch in the exported records, including text holding `;`, `"`, and a leading formula character.
- Read long numeric identifiers from the real XLSX file and assert they are string cells.
