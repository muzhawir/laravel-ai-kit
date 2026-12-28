---
name: tables
description: "Rules for table configuration, columns, filters and filter layout, record and toolbar actions, table layout, summaries, grouping, empty state, and custom data."
paths:
    - "app/Filament/Resources/**/Tables/*Table.php"
    - "app/Filament/Resources/*/*Resource.php"
    - "app/Filament/Resources/**/RelationManagers/*.php"
references:
    - https://filamentphp.com/docs/5.x/tables/overview.md
    - https://filamentphp.com/docs/5.x/tables/columns/overview.md
    - https://filamentphp.com/docs/5.x/tables/columns/text.md
    - https://filamentphp.com/docs/5.x/tables/columns/icon.md
    - https://filamentphp.com/docs/5.x/tables/columns/image.md
    - https://filamentphp.com/docs/5.x/tables/columns/color.md
    - https://filamentphp.com/docs/5.x/tables/columns/select.md
    - https://filamentphp.com/docs/5.x/tables/columns/toggle.md
    - https://filamentphp.com/docs/5.x/tables/columns/text-input.md
    - https://filamentphp.com/docs/5.x/tables/columns/checkbox.md
    - https://filamentphp.com/docs/5.x/tables/columns/custom-columns.md
    - https://filamentphp.com/docs/5.x/tables/filters/overview.md
    - https://filamentphp.com/docs/5.x/tables/filters/select.md
    - https://filamentphp.com/docs/5.x/tables/filters/ternary.md
    - https://filamentphp.com/docs/5.x/tables/filters/query-builder.md
    - https://filamentphp.com/docs/5.x/tables/filters/custom.md
    - https://filamentphp.com/docs/5.x/tables/filters/layout.md
    - https://filamentphp.com/docs/5.x/tables/actions.md
    - https://filamentphp.com/docs/5.x/tables/layout.md
    - https://filamentphp.com/docs/5.x/tables/summaries.md
    - https://filamentphp.com/docs/5.x/tables/grouping.md
    - https://filamentphp.com/docs/5.x/tables/empty-state.md
    - https://filamentphp.com/docs/5.x/tables/custom-data.md
---

# Tables

## Overview

> References: https://filamentphp.com/docs/5.x/tables/overview.md

- Import `Filament\Tables\Table`, `Filament\Tables\Columns\TextColumn`.
- Expect a column named with dot notation (e.g. `author.name`) to make Filament eager-load the results of that relationship.
- Expect `->columns()` to replace the entire column configuration; to add columns to an existing configuration without overriding it (e.g. one set in `Table::configureUsing()`), call `->pushColumns()`, which appends them instead.
- Authorize custom actions explicitly; visibility from `->hidden()` or `->visible()` based on a record's state does not replace authorization.
- Expect tables to be paginated by default, with a choice of 5, 10, 25, and 50 records per page; call `->paginated(false)` to disable pagination.
- Expect performance issues when passing very high numbers or `'all'` to `->paginated()`, since a large number of records can be loaded.
- Include the value of `->defaultPaginationPageOption()` in the pagination options.
- Expect pagination options, by default, to control only the choices shown in the page-size selector, not the values accepted from a client request; call `->enforcePaginationPageOptions()` to restrict the page size to the configured options, after which an invalid page size falls back to a valid saved selection or the default pagination option, and a saved selection no longer listed is discarded for the first option; numeric strings submitted by the selector are accepted.
- Expect `->enforcePaginationPageOptions()` to impose no limit beyond the options configured: with `'all'` or a very large number among them, users can still request that many records, so choose options appropriate for your data and server capacity.
- Expect `->enforcePaginationPageOptions()` not to enable pagination for a table configured with `->paginated(false)`.
- Before enabling `->enforcePaginationPageOptions()` globally, check tables that set their page size directly in PHP: when options are listed, the size must be included in that list; opt an individual table out with `->enforcePaginationPageOptions(false)`.
- Expect enforcement with an empty options list (`->paginationPageOptions([])`) to use the configured `->defaultPaginationPageOption()`, or the size initialized in the Livewire `$tableRecordsPerPage` property when the component first mounts, and 10 when neither is specified; saved or client-selected sizes do not replace that initial value.
- Expect the selected number of records per page to be persisted in the user's session by default; pass `false` to `->persistRecordsPerPageInSession()` to disable it.
- Expect Livewire to store pagination state in a `page` query string parameter by default, so with several tables on the same page one table's pagination state may overwrite another's; give each table a unique `->identifier()` to prevent this.
- Expect tables without an `->identifier()` to share the Livewire component class's default persisted session state; adding an identifier to an existing table starts it with fresh persisted state instead of importing the state previously shared by the component class.
- Expect `->queryStringIdentifier()` to change only the pagination query string parameter, not the table's persisted session state.
- Validate that a URL built from user-controlled data and passed to `->recordUrl()` does not use a dangerous scheme such as `javascript:` or `data:`, or the application is exposed to XSS; the simplest guard is wrapping the value in `Str::sanitizeUrl()`, which returns `null` for any URL that does not use `http`/`https` or a relative path.
- Add the order column passed to `->reorderable()` to the model's `$fillable` array when the model uses mass assignment protection.
- Expect `->reorderable()` not to support table queries that use `->groupBy()` or `->having()`: Filament saves the new order with an `UPDATE` query that includes no `GROUP BY` or `HAVING` clause, so a `->having()` constraint with bindings can make reordering fail with a database error, and records excluded from the table only by a `HAVING` clause are not excluded from the update.
- Expect pagination to be disabled in reorder mode; call `->paginatedWhileReordering()` to keep it.
- Expect `->readOnly()` to stop the table from running configured actions, reordering records, or saving inline column edits: header, record, toolbar, bulk, empty-state, and column actions are hidden and cannot be invoked through the table, including actions that only display information, and inline editing controls are disabled, while searching, sorting, filtering, pagination, record selection, and navigation URLs remain available; `->readOnly(false)` restores the configured capabilities.
- Never rely on `->readOnly()` for authorization: it controls only the table's built-in execution paths, and does not replace authorization for the application, prevent navigation to editing pages, or restrict custom Livewire methods.
- Expect `->lazyLoaded()` to load the table data in a separate request when the table enters the viewport.
- Pass `->loadingPlaceholder()` only a Blade view or an `Illuminate\Support\HtmlString` containing trusted HTML, kept decorative and free of interactive controls since Filament hides it from assistive technologies; expect it only during the initial lazy load, and use `->loadingSkeleton()` to show skeletons while already-loaded records are refreshed.
- Expect no direct Laravel Scout integration: to filter by Scout results, pass `->searchUsing()` a closure that applies `->whereKey()` with the keys Scout returns, and check performance with your search engine and dataset, especially when searches match many records.
- Make at least one column `->searchable()` for the global search input to show, or call `->searchable()` on the entire table when Scout already controls which columns are searchable.
- Expect `->persistInSession(false)` to disable every kind of session persistence, including the column manager, which is persisted by default.
- Expect persisted filters, global searches, and individual column searches to be isolated to the current tenant under Filament tenancy, while sorting, grouping, column configuration, and records per page remain shared between tenants for the same table component and `->identifier()`; in existing applications that use tenancy, persisted searches start fresh for each tenant after upgrading, existing search state remains available when no tenant is active, and other existing state keeps its tenant-sharing behavior.

## Columns: Overview

> References: https://filamentphp.com/docs/5.x/tables/columns/overview.md

- Import `Filament\Tables\Columns\TextColumn`, `Filament\Tables\Table`, `Filament\Tables\Columns\TextInputColumn`.
- Create each column with `make()`, passing its unique name, which usually corresponds to an attribute of the Eloquent model, with dot notation to access attributes within relationships.
- Expect `->default()` to treat its state as if it were real when the column's state is `null` (image and color columns display the default image or color), unlike `->placeholder()`, which is always text and never treated as state.
- Name a relationship aggregate column as Laravel stores its result: `users_count` for `->counts('users')`, `users_exists` for `->exists('users')`, and `users_avg_age` for `->avg('users', 'age')`.
- Expect `->exists()` to rely on Laravel's `withExists()`, which does not support SQL Server; use `->counts()` instead there to display the number of related records.
- Expect the attribute of a `->counts()`, `->exists()`, or aggregate (`->avg()`, `->max()`, `->min()`, `->sum()`) column to remain available on `$record` when Filament fetches a record for a table action or editable column update, even if the column is hidden or toggled off, but not to be guaranteed when rendering table rows.
- Call `->sortable()` to make a column sortable; Filament applies `->orderBy()` on the column's name, so for a column whose state is customized or comes from an Eloquent accessor, pass `->sortable()` an array of real database columns or a `query` function.
- Expect `->defaultSort()` to apply only when no other sort is applied, in `'asc'` direction unless the second parameter says otherwise; given a table column's name, it uses that column's sorting behavior, also when the column is toggled off, and preserves any sort direction the user has selected for that column; to sort by a column that exists neither in the table nor in the database, pass `->defaultSort()` a query function instead.
- Expect Filament to add a primary key sort to the table query by default, in the same direction as the other sort column, to keep record order consistent; call `->defaultKeySort(false)` when the table has no primary key or to disable this behavior.
- Call `->searchable()` to make a column searchable; by default Filament applies a `where` clause for the column name and treats search terms as literal text, so `%` and `_` do not act as SQL wildcard characters; for a column whose state is customized or comes from an Eloquent accessor, pass `->searchable()` an array of real database columns or a `query` function.
- Expect PostgreSQL JSON search selectors such as `meta->tags[0]` and `meta->tags->0` to use integer array indices; to search literal object keys named `0` or `tags[0]`, single-quote the path segment (`meta->'0'`, `meta->'tags[0]'`), and update search columns that used unquoted numeric or bracket-containing segments for literal object keys; this quoting applies to PostgreSQL search columns only, not to query-builder filter constraint names.
- Expect a column searched with `isIndividual: true` to stay searchable from the table's global search input; pass `isGlobal: false` as well to disable that while keeping the individual search.
- Expect the table search to split the search term into words searched separately by default, which can hurt performance on large datasets; call `->splitSearchTerms(false)` on the table to disable it.
- Expect `->splitIndividualSearchTerms()` on a column to affect only that column's individual search; splitting for the table's global search is controlled by the table's `->splitSearchTerms()`.
- Expect a column `->url()` to override the record URL for those cells only when both are set.
- Validate that a URL built from user-controlled data and passed to `->url()` does not use a dangerous scheme such as `javascript:` or `data:`, or the application is exposed to XSS; the simplest guard is wrapping the value in `Str::sanitizeUrl()`, which returns `null` for any URL that does not use `http`/`https` or a relative path.
- Give every `Action` object passed to a column's `->action()` a name unique among the actions within the table.
- Expect a cell with `->disabledClick()` not to be clickable when row URLs are enabled.
- Accept a nullable `$record` in a column's `->hidden()` or `->visible()` callback and handle `null` explicitly: visibility callbacks of columns and layouts are also evaluated without a record when Filament determines table-wide visibility, search, and sort capabilities, so return `false` from `->hidden()` or `true` from `->visible()` when there is no record if the column should remain available to those table-wide features; when rendering or interacting with a particular record, Filament evaluates visibility with that record.
- Accept `?stdClass` for `$rowLoop` in a visibility callback and handle `null`, since the loop is available only during row rendering, not in table-wide checks or direct server interactions.
- Never use visibility as authorization or query scoping: hiding content for individual records does not prevent those records from matching searches or affecting sorting; restrict edits with editable-column authorization (`->authorize()`) or `->disabled()`, and scope the table query to restrict access to records.
- Expect toggleable columns to be visible by default; pass `isToggledHiddenByDefault: true` to `->toggleable()` to hide them.
- Expect column manager changes (toggling and reordering columns) to be deferred until the user clicks "Apply" by default; call `->deferColumnManager(false)` to make them live.
- Expect Filament to persist the table's columns in the user's session by default; call `->persistColumnsInSession(false)` to prevent it.
- Expect a `->lazyLoadedState()` cell to start loading when it enters the viewport and to load again whenever the table rerenders (e.g. after filtering or changing pages); only rendered cells are loaded, each ungrouped cell through its own Livewire async action and each group through one, and these actions run concurrently instead of queuing behind other actions on the same component.
- Treat `->lazyLoadedState()` loaders as read-only: return the state to display instead of mutating the Livewire component or persisting UI state inside a loader, since each loader runs as a Livewire async action concurrently with other actions on the same component, without ordering guarantees for component mutations.
- Expect a lazy-loaded column's state to be resolved for rendering only, so other server-side callbacks see `null` when accessing it: use record data instead of `$state` for visibility, lazy loading conditions, group names, keys, cell URLs, and cell actions.
- Return from the `->state()` function of a `Filament\Support\State\LazyLoadedStateGroup` an array of raw states containing every requested key: duplicate target keys and missing result keys are rejected, `null` is a valid value, the individual columns' `state()` functions are not called for grouped values, and Filament still applies each column's separator, default state, and formatting.
- Pass a record-specific `key` to `->lazyLoadedState()` when one group spans several rows, since the key is the column name by default, and process multiple records through the injected `$records` rather than assuming the injected `$record`, evaluated using the first column in the group request, represents every cell.
- Expect each call to `->extraAttributes()`, `->extraCellAttributes()`, or `->extraHeaderAttributes()` to overwrite the attributes of the previous call by default; pass `merge: true` to merge them instead; when merging, each callback registration is evaluated separately, even if the same callback is registered more than once.
- Authorize every editable column: editable columns do not check model policies by default, even in strict authorization mode; call `->authorize()` to check the record's `update()` policy, or pass another ability name (e.g. `->authorize('updateTitle')`) or a callback returning a boolean or an `Illuminate\Auth\Access\Response`, after which denied columns are disabled and changes are rejected on the server.
- Expect ability checks of `->authorize()` to use Laravel's Gate, including its authorization callbacks: a missing policy or ability denies access unless a Gate callback grants it, and strict mode does not turn these denials into exceptions.
- Expect a column's own `->authorize()` call to override one configured globally with `configureUsing()`, `->authorize(true)` or `->authorize(null)` to skip authorization, and `->disabled()` still to disable an authorized column.
- Expect an editable column update to re-render the whole Livewire component, and the browser to update the entire table, by default; `->partiallyRenderAfterStateUpdated()` re-renders only the updated cell, plus the columns of the same record named in `->partiallyRenderColumnsAfterStateUpdated()`: anything else that depends on the updated record, such as other rows or content outside the table, is not updated until the component next renders, columns not visible in the table are skipped, and a table with summaries or a content layout renders the whole component instead.
- Name injected utility parameters exactly as documented (`$state`, `$record`, `$relatedRecord`, `$rowLoop`, `$livewire`, `$component`, `$table`), or Filament does not know what to inject.
- Expect `$relatedRecord` to be available only while an individual relationship value is being evaluated, while `$record` keeps the current table record; when multiple text values are joined into a comma-separated list, item styling is evaluated for the joined list instead, so use `->badge()` or `->listWithLineBreaks()` to evaluate it for each related record.
- Define an injected `$rowLoop` parameter as nullable (`?stdClass $rowLoop`) and handle `null` when the callback runs outside row rendering.

## Columns: Text column

> References: https://filamentphp.com/docs/5.x/tables/columns/text.md

- Import `Filament\Tables\Columns\TextColumn`, `Filament\Support\Icons\Heroicon`.
- Expect date formatting methods to use Filament's default timezone when no `->timezone()` is passed to the column; set that default with `FilamentTimezone::set()` (`Filament\Support\Facades\FilamentTimezone`) in a service provider's `boot()` method.
- Expect Filament's default timezone to apply only when the column stores a time: for a date-only column (`->date()` instead of `->dateTime()`) it is not applied, to prevent timezone shifts on dates without times.
- Expect Filament's HTML sanitizer used by `->html()` to permit inline `style` attributes, so CSS properties like `background: url(...)` or `position: fixed` are not stripped; restrict the sanitizer's default configuration when the content comes from untrusted users.
- Expect `->html()` to sanitize the HTML before rendering, while an `HtmlString` or a `view()` returned from `->formatStateUsing()` is not sanitized; ensure such raw HTML is safe before rendering it, since malicious content can lead to XSS.
- Expect `->expandableLimitedList()` to work only with `->listWithLineBreaks()` or `->bulleted()`, where each item is on its own line.
- Expect `->copyable()` to work only when SSL is enabled for the app.

## Columns: Icon column

> References: https://filamentphp.com/docs/5.x/tables/columns/icon.md

- Import `Filament\Tables\Columns\IconColumn`.
- Expect Filament to detect a model attribute cast as `bool` or `boolean` and display it as a boolean icon without `->boolean()`; call `->boolean()` for any other true/false state.

## Columns: Image column

> References: https://filamentphp.com/docs/5.x/tables/columns/image.md

- Import `Filament\Tables\Columns\ImageColumn`.
- Expect an image path in the state to be relative to the root of the default storage disk defined in the configuration file (`local` by default, or the `FILESYSTEM_DISK` environment variable); pass another disk name to `->disk()` to deviate from it.
- Set descriptive `->alt()` text so screen reader users understand each image; without it the image is rendered with an empty `alt` attribute, which marks it as decorative.
- Always set meaningful `->alt()` text on an image that links to a URL, since its alt text becomes the link's accessible name; otherwise screen reader users encounter a link with no name.
- Expect images to use `private` visibility by default unless the disk is named `public`: the default depends on the disk's name, not its filesystem configuration, and Filament generates temporary URLs for private images when the disk supports them, falling back to permanent URLs when it cannot.
- Enable local temporary URLs by adding `'serve' => true` to the disk's configuration in `config/filesystems.php` when the application uses the `local` disk and needs them.
- Expect `->visibility('public')`, for images that are already publicly accessible, to use permanent URLs without changing the disk or making private files publicly accessible.
- Expect the column to check on the backend whether each image exists when the schema loads, which can be time-consuming with remote storage and many images; call `->checkFileExistence(false)` to disable it.
- Expect each call to `->extraImgAttributes()` to overwrite the attributes of the previous call by default; pass `merge: true` to merge them instead.

## Columns: Color column

> References: https://filamentphp.com/docs/5.x/tables/columns/color.md

- Import `Filament\Tables\Columns\ColorColumn`.
- Expect `->copyable()` to work only when SSL is enabled for the app.

## Columns: Select column

> References: https://filamentphp.com/docs/5.x/tables/columns/select.md

- Import `Filament\Tables\Columns\SelectColumn`.
- Pass options to the column, e.g. with `->options()`.
- Use both `->getOptionsSearchResultsUsing()` and `->getOptionLabelUsing()` to provide custom search results instead of `->options()`: filter the search results with the user's `$search`, and return `null` from `->getOptionLabelUsing()` for an option that is not valid.
- Avoid lowering `->optionsSearchDebounce()` too much (1000 milliseconds by default), as the high number of network requests can make the select slow and unresponsive.
- Expect a searchable relationship select to search the relationship's title column by default; pass an array of columns to `->searchableOptions()` to search across several.
- Group any `orWhere()` conditions inside a `where()` callback in the `modifyQueryUsing` function (the third parameter of `->optionsRelationship()`), so the query's other conditions still apply; when returning a new query, keep the relationship's existing constraints, and when selecting specific columns, include the related key: the default lookup rejects an option whose key does not match the selected value, but does not fix the query itself.
- Expect `->optionsRelationship()` options to be remembered for the duration of the table page by default, separately for each distinct relationship query, so rows share their options unless the relationship method scopes its query differently for each record; call `->rememberOptions(false)` to disable it.
- Disable option remembering with `->rememberOptions(false)` when you need record-specific options or disabled options that depend on a function, such as a `modifyQueryUsing` function, relationship name, title attribute, or option label that uses the record: remembered options are the same for every record with the same relationship query, so those do not work correctly.
- Expect Filament to escape HTML in option labels by default; after `->allowOptionsHtml()`, ensure the HTML is safe to render, or the application is vulnerable to XSS.
- Avoid raising `->optionsLimit()` (50 by default) too high, as high in-browser memory usage can make the select slow and unresponsive.
- Expect Filament to apply the `in` rule to every select by default, deciding whether the selected value exists by the presence of a valid option label and whether that option is disabled; with a custom search query, define `->getOptionLabelUsing()` so the selected value can be validated, returning `null` for an invalid option and the label for a valid one (`->optionsRelationship()` defines it for you).
- Return a label from `->getOptionLabelUsing()` only when the key of the record you find is the selected value, if you disable options: a database lookup such as `Author::find($value)` can also find a record for a value that is not exactly its key (e.g. `'02'` for the key `2`), Filament then accepts that value, and a `->disableOptionWhen()` check for `'2'` does not match it.
- Authorize every select column: by default it does not check model policies, so without an authorization check users can update the column for any record accessible through the table query, even when the record's `update()` policy denies its edit page; call `->authorize()` to check the record's `update()` policy, or pass a different ability (e.g. `->authorize('updateStatus')`) or a custom callback, after which denied columns are disabled and changes are rejected on the server.
- Check permission for the specific attribute being changed, and authorize the operation too when the column updates a related model or pivot; alternatively, use a resource edit page or a policy-backed `EditAction` to apply the resource's edit authorization.

## Columns: Toggle column

> References: https://filamentphp.com/docs/5.x/tables/columns/toggle.md

- Import `Filament\Tables\Columns\ToggleColumn`.
- Authorize every toggle column: by default it does not check model policies, so without an authorization check users can update the column for any record accessible through the table query, even when the record's `update()` policy denies its edit page; call `->authorize()` to check the record's `update()` policy, or pass a different ability (e.g. `->authorize('updateAdminStatus')`) or a custom callback, after which denied columns are disabled and changes are rejected on the server.
- Check permission for the specific attribute being changed, especially sensitive attributes such as administrator access, and authorize the operation too when the column updates a related model or pivot; alternatively, use a resource edit page or a policy-backed `EditAction` to apply the resource's edit authorization.

## Columns: Text input column

> References: https://filamentphp.com/docs/5.x/tables/columns/text-input.md

- Import `Filament\Tables\Columns\TextInputColumn`.
- Authorize every text input column: by default it does not check model policies, so without an authorization check users can update the column for any record accessible through the table query, even when the record's `update()` policy denies its edit page; call `->authorize()` to check the record's `update()` policy, or pass a different ability (e.g. `->authorize('updateEmail')`) or a custom callback, after which denied columns are disabled and changes are rejected on the server.
- Check permission for the specific attribute being changed, and authorize the operation too when the column updates a related model or pivot; alternatively, use a resource edit page or a policy-backed `EditAction` to apply the resource's edit authorization.

## Columns: Checkbox column

> References: https://filamentphp.com/docs/5.x/tables/columns/checkbox.md

- Import `Filament\Tables\Columns\CheckboxColumn`.
- Authorize every checkbox column: by default it does not check model policies, so without an authorization check users can update the column for any record accessible through the table query, even when the record's `update()` policy denies its edit page; call `->authorize()` to check the record's `update()` policy, or pass a different ability (e.g. `->authorize('updateAdminStatus')`) or a custom callback, after which denied columns are disabled and changes are rejected on the server.
- Check permission for the specific attribute being changed, especially sensitive attributes such as administrator access, and authorize the operation too when the column updates a related model or pivot; alternatively, use a resource edit page or a policy-backed `EditAction` to apply the resource's edit authorization.

## Columns: Custom columns

> References: https://filamentphp.com/docs/5.x/tables/columns/custom-columns.md

- Import `Filament\Tables\Columns\Column`.
- Expect table columns not to be Livewire components: their public properties are not available as variables in the Blade view, public methods are reached as variable functions such as `$getState()` or through the `$column` instance, and making a method public does not expose it to remote calls from Livewire.
- Type a custom configuration method's parameter and property to accept a `Closure`, and pass the stored value to `$this->evaluate()` in the getter, so utilities are injected into a user's function and a static value is returned as is.

## Filters: Overview

> References: https://filamentphp.com/docs/5.x/tables/filters/overview.md

- Import `Filament\Tables\Table`, `Filament\Tables\Filters\Filter`, `Filament\Actions\Action`.
- Create each filter in `->filters()` with `Filter::make()`, passing its unique name, then pass `->query()` a callback that applies the filter's scope; with the default checkbox, that callback is applied only while the checkbox is checked.
- Expect filter changes to be deferred until the user clicks an "Apply" button by default; call `->deferFilters(false)` to make the filters live.
- Expect all records to be deselected when the filters change by default; call `->deselectAllRecordsWhenFiltered(false)` to disable it.
- Expect filters' `->query()` callbacks to run together inside a `where()` group; group your own `orWhere()` conditions inside another `where()` callback so they do not bypass other filters.
- Pass `->baseQuery()` a closure that receives the base query to modify the base query directly (e.g. removing a global scope), and group any `orWhere()` conditions there inside a `where()` callback so the query's other conditions still apply.
- Expect active filter conditions to be applied by default when Filament resolves a record the user interacts with (e.g. clicking an action button); after `->excludeWhenResolvingRecord()`, the filter's `->query()` callback is not applied when resolving records, while its `->baseQuery()` callback still is.
- Never make filters the only tenant or ownership restriction, since the client controls them: apply mandatory restrictions in the resource's `getEloquentQuery()` or the table's `->modifyQueryUsing()`, authorize operations separately, and never let `->excludeWhenResolvingRecord()`, which only changes record resolution, remove the application's authorization boundary.
- Name injected utility parameters exactly as documented (`$filter`, `$livewire`, `$table`), or Filament does not know what to inject.

## Filters: Select filters

> References: https://filamentphp.com/docs/5.x/tables/filters/select.md

- Import `Filament\Tables\Filters\SelectFilter`.
- Never use `->options()` as an authorization boundary: it only constrains what the dropdown displays, the submitted value is not checked against it before the filter runs, and `apply()` passes any value from a tampered Livewire request straight into `whereIn`/`where`; to hide values from a group of users, scope the table query itself (e.g. with `->modifyQueryUsing()` or a global scope on the resource) so the restricted rows are never reachable.
- Expect a select filter to scope the query by the column named after the filter, without a custom `->query()`; pass another column to `->attribute()` to change it.
- Expect a `->multiple()` select filter to show records that match any of the selected options.
- Expect a `->relationship()` select filter to exclude all records with an empty relationship once an option is selected; pass `hasEmptyOption: true` to `->relationship()` to add a "None" option that includes them.
- Group any `orWhere()` conditions inside a `where()` callback in the query function passed as the third parameter of `->relationship()`, so the query's other conditions still apply.
- Pass `->default()` a single option value on a single select filter, and an array of option values on a `->multiple()` one.

## Filters: Ternary filters

> References: https://filamentphp.com/docs/5.x/tables/filters/ternary.md

- Import `Filament\Tables\Filters\TernaryFilter`.
- Call `->nullable()` to filter a nullable column whose null value marks the false state (e.g. unverified users with a null `email_verified_at`).
- Expect a ternary filter to scope the query by the column named after the filter; pass another column to `->attribute()` to change it.

## Filters: Query builder

> References: https://filamentphp.com/docs/5.x/tables/filters/query-builder.md

- Import `Filament\QueryBuilder\Constraints\TextConstraint`, `Filament\Tables\Filters\QueryBuilder`, `Filament\QueryBuilder\Constraints\DateConstraint`, `Filament\QueryBuilder\Constraints\Operators\IsFilledOperator`.
- Expect text constraint operators to treat the entered text as literal text, so `%` and `_` do not act as SQL wildcard characters.
- Expect number constraints to allow decimal values by default; call `->integer()` to allow only integers.
- Expect date constraints to filter by date only by default; call `->time()` to enable time-based filtering on a datetime column.
- Expect the date-only `isAfter`, `isBefore`, `isDate`, and `isYear` operators, including their inverses, to compare the column with date boundaries by default on MySQL, MariaDB, and PostgreSQL, so an ordinary index on the column can be used; range comparisons expect valid dates in native date or datetime columns; `isMonth` still extracts the month, time-based comparisons enabled by `->time()` are unchanged, and SQLite, SQL Server, other database connections, nonstandard search dates, and years outside the portable range retain date and year extraction.
- Normalize invalid stored dates and review your database connection timezone before relying on range comparisons: they can return different results from date or year extraction for incomplete or invalid MySQL/MariaDB dates such as `2024-00-00` or `2024-02-30`, and on PostgreSQL timezone-aware columns around historical midnight timezone transitions when the connection uses a non-UTC timezone; call `->dateQueriesUsingRanges(false)` when the application needs the database's date extraction behavior, or when filtering must follow a non-UTC connection timezone exactly.
- Expect `->dateQueriesUsingRanges(false)` to use Laravel's `whereDate()` and `whereYear()` without selecting or converting timezones (on PostgreSQL, extraction from timezone-aware columns uses the connection timezone), and date extraction queries to need a matching expression or computed-column index instead of an ordinary column index; with an existing expression index, retain extraction or add an ordinary column index for range queries.
- Never rely on a select constraint's `->options()` to restrict access to records: users can remove the rule, and rules that fail validation are ignored; to hide values from a group of users, apply the mandatory restriction to the table's underlying query with the resource's `getEloquentQuery()`, the table's `->modifyQueryUsing()`, or a global scope on the model, since `->modifyRelationshipQueryUsing()` only scopes the relationship query of that individual rule, which the user can omit; handle authorization for operations on records separately.
- Expect a `->multiple()` select constraint to show records that match any of the selected options, and `IsRelatedToOperator` with `->multiple()` to show records that match any of the selected related records.
- Expect relationship constraints to include only operators appropriate for a singular relationship, like a `BelongsTo`, by default; mark the constraint `->multiple()` for a relationship such as a `HasMany` or `BelongsToMany`.
- Expect `RelationshipConstraint` not to support `->nullable()` like other constraints: a `->multiple()` relationship shows an option to filter out empty relationships, a singular one shows it only after `->emptyable()`, and `->emptyable(false)` hides it for a `->multiple()` relationship that must always have at least one related record.
- Expect constraints not to show an option to filter `null` values by default; call `->nullable()` to add the "Is filled" and "Is blank" operators.
- Expect no limit on the rule tree by default, although the rules are stored in the Livewire component's state and submitted with each request; set `->maxRules()` and `->maxNestingDepth()` to protect against an excessively large or deeply nested rule set consuming too much server memory or CPU.
- Expect `->maxRules()` to count individual conditions only, with "OR" groups bounded separately by `->maxNestingDepth()`; a submitted rule tree that still exceeds either limit (e.g. from a tampered request) is ignored, applying no constraints instead of filtering the table.
- Expect `->operators()` to remove all of a constraint's default operators and register only those passed; use `->pushOperators()` to add operators to the end of the list, or `->unshiftOperators()` to add them to the start.
- Define operators for every custom `Constraint::make()` with `->operators()`.
- Call `->castToString()` on the `IsFilledOperator` of a custom constraint that filters a numeric or boolean column, to prevent MySQL, MariaDB, and SQL Server from treating `0` and `false` as blank; the default operators of `NumberConstraint` and `BooleanConstraint` already enable it, so enable it on your replacement `IsFilledOperator` when you replace their operators with `->operators()`; it does not change PostgreSQL, which always casts the comparison to text, or SQLite, which needs no cast.
- Use an operator's `->baseQuery()` to work directly with the rule's model (e.g. with `whereHas()`), and its `->query()` for conditions on the constraint's column, including columns on a relationship; both work inside nested "OR" groups, and an operator's `->baseQuery()`, unlike a filter's `->baseQuery()`, still runs inside the filter's condition groups.
- Extend `Operator` and return the components from `getFormSchema()` when an operator needs input fields; when extending a built-in operator, use `parent::getFormSchema()` to retain its fields.
- Expect constraint picker groups only to organize the picker, without changing how the query is evaluated.
- Name constraint groups in `->constraints()` with keys that PHP keeps as string array keys: integer keys, including numeric strings such as `'2026'` that PHP converts to integers, are treated as ungrouped lists of constraints.

## Filters: Custom filters

> References: https://filamentphp.com/docs/5.x/tables/filters/custom.md

- Import `Filament\Tables\Filters\Filter`, `Filament\Forms\Components\DatePicker`.
- Use `->indicateUsing()` to display an active indicator for a filter with a custom schema (`->form()`); a filter without an indicator is not counted in the badge of active filters.
- Set the field with `->removeField()` on each `Indicator` object when `->indicateUsing()` returns several indicators associated with different fields, so the correct field is reset when the filter is removed.

## Filters: Filter layout

> References: https://filamentphp.com/docs/5.x/tables/filters/layout.md

- Import `Filament\Tables\Table`, `Filament\Tables\Enums\FiltersLayout`.
- Insert each filter into the closure of `->filtersFormSchema()` from the `$filters` array it receives, keyed by the filter's name.

## Actions

> References: https://filamentphp.com/docs/5.x/tables/actions.md

- Import `Filament\Tables\Table`, `Filament\Actions\BulkAction`, `Filament\Actions\Action`.
- Pass a unique name to `make()` when creating a record action or a bulk action, then pass a callback to `->action()` that executes the task (or, for a record action, a function to `->url()` that creates a link).
- Authorize custom record actions explicitly; for a URL action, the destination route must also authorize access.
- Call `->selectable()` to force the table to be selectable when no bulk actions are defined, and `->accessSelectedRecords()` on a record action to receive the `$selectedRecords` parameter.
- Authorize access to the source record and permission to update each selected record before a record action copies data to `$selectedRecords`; selecting a record does not authorize the operation.
- Authorize custom bulk actions explicitly; `->authorizeIndividualRecords()` calls the named policy method for each selected record, and a record the policy denies is left out of the bulk action's `$records`.
- Return one row per selectable record key from a bulk-action query: joins that repeat the same model key are not supported, so filter by related records with `whereHas()` or `whereExists()` instead; many-to-many relationships using `allowDuplicates()` remain supported because each pivot row has its own primary key.
- Set `->successNotificationTitle()` and `->failureNotificationTitle()` to send a notification after a bulk action completes, since with individual record authorization the user may not know how many records were affected.
- Return a `DenyResponse` (`Filament\Support\Authorization\DenyResponse`) instead of `Response::deny()` from a policy method to give a message about how many records were denied; its first `make()` argument is a unique key for the failure type, failures with the same key are grouped into one message, and messages with different keys are concatenated.
- Call `->reportBulkProcessingFailure()` at most once per record, and do not proceed with the action for that record once it is called.
- Use `->selectableRecordsQuery()` instead of `->checkIfRecordIsSelectableUsing()` on large tables: to count the selectable records across all pages, the callback makes Filament load every filtered record, while the query adds the condition to the database query and counts them with a single `COUNT` query; the query also limits which records a bulk action receives, and with both methods a record must satisfy both.
- Use `->selectableRecordsQuery()` only to add `where()` conditions or relationship constraints such as `whereHas()`, never to change the selected columns, joins, ordering, or pagination; it is scoped to a nested `where()` clause, so `orWhere()` does not override the table's existing constraints.
- Expect `->selectCurrentPageOnly()` to change only the selection controls, not which records a bulk-action request can select; enforce a maximum selection size with `->maxSelectableRecords()`, and keep authorizing, since selection controls do not replace authorization.
- Expect a bulk action to load all selected Eloquent records into memory before passing them to `->action()` by default, which can exceed the PHP memory limit for large selections; call `->chunkSelectedRecords()` when processing a large number of records, after which `$records` is a `LazyCollection`.
- Expect chunking not to limit the total number of records processed: combine it with `->maxSelectableRecords()` to limit the selection size, and avoid collecting the entire lazy collection into memory, which removes the benefit of chunking.
- Expect chunked traversal of a bounded selection to use primary-key or pivot-key order, after Filament loads the selected keys into memory, while sorting decides which records fall within the limit; with `->checkIfRecordIsSelectableUsing()`, Filament must also load models to calculate the initial selection total, which `->selectableRecordsQuery()` avoids.
- Expect `->fetchSelectedRecords(false)` to pass only the IDs of the selected records to `->action()`, still loaded into a collection in memory, so it uses less memory than fetching models but does not make an unlimited selection memory-safe.
- Apply `->orderBy()` to `$action->getSelectedRecordsQuery()` before reading it when the action depends on ordering, since for bounded selections the returned IDs and selected-records query results are not guaranteed to keep the sort order.

## Layout

> References: https://filamentphp.com/docs/5.x/tables/layout.md

- Import `Filament\Tables\Columns\TextColumn`, `Filament\Tables\Columns\Layout\Split`, `Filament\Support\Enums\FontWeight`, `Filament\Tables\Columns\Layout\Stack`.
- Set `->grow(false)` on the columns within an aligned stack, otherwise they stretch to fill the stack's width and follow their own alignment instead of the stack's.
- Accept a nullable `$record` in a layout's `->hidden()` or `->visible()` callback and handle `null` (e.g. return `false` from `->hidden()` when `$record` is `null`) to keep its child columns available for table-wide search and sorting; hiding a layout for individual records does not scope the table query.
- Render the components passed to a `View` layout's `->components()` yourself in its Blade file, looping over `$getComponents()` and calling `->record($getRecord())`, `->recordKey($getRecordKey())`, `->rowLoop($getRowLoop())`, and `->renderInLayout()` on each.

## Summaries

> References: https://filamentphp.com/docs/5.x/tables/summaries.md

- Import `Filament\Tables\Columns\TextColumn`, `Filament\Tables\Columns\Summarizers\Sum`, `Filament\Tables\Columns\Summarizers\Average`, `Filament\Tables\Columns\Summarizers\Range`.
- Expect a summary row for the current page of data and, when multiple pages are available, a total summary row for all data by default; pass `pageCondition` and `allTableCondition` to the table's `->summaries()` to control which rows appear.
- Never add summarizers to the first column of a table: it renders the heading and subheadings of the summary section.
- Expect an `Average` summarizer's custom `->query()` on SQL Server to throw a `LogicException` when it combines `distinct()` with `union()`, `unionAll()`, or `having()` on the same summary query; use these operations separately, or combine them within the table's source query before Filament builds the summary query.
- Expect a `Count` summarizer to count every row of its dataset; to count anything other than the number of rows, scope the dataset with `->query()`.
- Expect a `Range` summarizer's `->minimalDateTimeDifference()` to use Filament's default timezone for a date-time column, and no default timezone for a date-only column, to avoid shifting calendar dates; when the column sets a timezone with `->timezone()` or a date formatting method's `timezone` argument, pass the same `timezone` to `->minimalDateTimeDifference()`.
- Expect a function passed as the summarizer's `timezone` to be evaluated for the whole range, without a row record, and the column's timezone functions not to be used to format summaries, since individual rows may use different timezones.
- Expect `Range` to exclude null values by default; call `->excludeNull(false)` to include them.
- Use `->hiddenLabel()` instead of an empty-string label to hide a summarizer's label, so it stays accessible to screen readers.
- Omit the `$query` parameter from a summary's `->hidden()` or `->visible()` callback, or allow `null` and handle it, on a custom-data table without an Eloquent query: there, a summary whose callback requires a non-nullable `$query` is hidden.

## Grouping rows

> References: https://filamentphp.com/docs/5.x/tables/grouping.md

- Import `Filament\Tables\Table`, `Filament\Tables\Grouping\Group`.
- Expect groups to be ordered ascending by default; pass the `direction` argument to `->defaultGroup()` to order them descending.
- Expect a group's key to be the value of the attribute by default, used internally as the group's raw identifier instead of its title; return another key from `->getKeyFromRecordUsing()` on the `Group` object to change it.
- Expect groups with `->collapsible()` to be expanded when the table loads by default; call `->collapsedGroupsByDefault()` on the table to collapse them.
- Expect the summaries of a group that uses a relationship and `->groupQueryUsing()`, or a relationship that returns many records, to join the related table without applying all of the relationship's constraints or the related model's global scopes, such as tenancy scopes (only the soft-delete scope is applied): rows whose related record is hidden by a global scope, or excluded by a relationship constraint, may be included in a group's summary.

## Empty state

> References: https://filamentphp.com/docs/5.x/tables/empty-state.md

- Import `Filament\Tables\Table`.

## Custom data

> References: https://filamentphp.com/docs/5.x/tables/custom-data.md

- Import `Filament\Tables\Columns\TextColumn`, `Filament\Tables\Table`, `Filament\Actions\Action`, `Filament\Support\Icons\Heroicon`.
- Key the array returned by `->records()` by unique and consistent record IDs, to ensure proper diffing and state tracking and prevent record integrity issues during Livewire interactions and updates.
- Keep record keys stable across sorting, filtering, and pagination (e.g. an API's `id`), so a selection or mounted action keeps identifying the same record when the source changes its order, and handle failed requests separately instead of treating an empty array as a successful response.
- Return from `->records()` only data the current user may access, including tenant and ownership restrictions applied at the data source before sorting or paginating: Filament applies no Eloquent global scopes and checks no model policies for array records, and search terms, filters, and record selections are client-controlled, so they must never determine which data the user is authorized to access.
- Authorize custom actions on array records explicitly, with an `->authorize()` callback or a check in the action's callback before accessing or changing data: permission to display a row does not imply permission to create, update, or delete it, the destination route of a URL action must authorize access independently, and an API credential's access to the upstream service does not establish the current user's permission.
- Treat a column name as a key of the array returned by `->records()`, and type `$record` as `array` instead of `Model` in column functions and action callbacks.
- Handle sorting, searching, individual column searches, filtering, and pagination yourself inside `->records()`, since the built-in features use SQL: inject `$sortColumn` and `$sortDirection` (`null` when no sort is applied), `$search` (`null` when no search is used), `$columnSearches`, `$filters`, and `$page` with `$recordsPerPage`, and return a `LengthAwarePaginator` to get Filament's pagination controls.
- Read filter values from each filter's form field names, not from `$filters['filterName']` directly: `isActive` for a checkbox or toggle filter without a custom schema (`$filters['featured']['isActive']`), `value` for a select filter (`$filters['author']['value']`), and the field's own name for a custom schema filter (`$filters['creation_date']['date']`).
- Add an `options` argument with the `pageName` to the `LengthAwarePaginator` when several custom tables on a page are distinguished with `->queryStringIdentifier()`, appending the required `Page` suffix to the custom identifier (e.g. `options: ['pageName' => 'customIdentifierPage']`).
- Call `$this->resetTable()` in an action that changes the state of a record on the current page, since custom data is not refreshed automatically after an action is executed.
- Give a bulk action that selects records across pages a way to fetch them with `->resolveSelectedRecordsUsing()`, a function of `$keys` returning a `Collection` of record data, otherwise only the records of the current page are returned.
- Treat the `$keys` passed to `->resolveSelectedRecordsUsing()` as client-controlled: return only records the current user may access, with the same tenant and ownership restrictions as `->records()`, and authorize the intended operation on each returned record before processing it, since selection is not authorization.
- Expect Filament to track deselected records instead of selected ones after the user selects all records across pages; inject `$isTrackingDeselectedKeys` and `$deselectedKeys` into `->resolveSelectedRecordsUsing()` to filter out the deselected records in that case.
- Add authentication, authorization for each operation, input validation, error handling, and rate limiting appropriate to the API before adapting the external API examples (built on the DummyJSON demonstration API) for production, since Filament does not authorize array records or scope them to a tenant.
- Check the current user's permission for each operation and record before loading modal data or sending an API request from an action, and enforce tenant or ownership restrictions in the API or server-side data access: modal confirmation, form validation, API authentication, and a read-only modal do not replace those checks.
- Handle failed API requests before showing a success notification from an action.
- Enforce both constraints yourself when search and a filter must combine against an external API (an API that supports them together, or filtering the complete matching dataset before paginating), since in the documented example search takes precedence over the category filter; never let a client-controlled filter be the authorization boundary, and enforce the current user's access restrictions on every endpoint, regardless of the search or filters chosen.

---

## Project Conventions

### Lazy-load every table and persist search and sort

> Extends: [Overview](#overview)

- Call `->lazyLoaded()` on every resource table; relation managers inherit it through `$relatedResource`.
- Call `->persistSearchInSession()` and `->persistSortInSession()` on every resource table.

### Keep table closures one expression

> Extends: [Overview](#overview)

Applies `resources.md` → "Keep Filament classes declarative" to tables.

- Keep column, filter, and row-action closures to one expression or a one-line helper call.
- Extract a filter `->query()` with branching (to a filter helper or a query class with an `applyTo{Models}()` method, shared when another table has it), a `SelectFilter` option query that the form's `Select` reuses, a column `->state()` or `->sortable(query:)` or `->searchable(query:)` with joins or branching (pass a first-class callable such as `SearchHelper::authorName(...)`), a multi-expression `->modifyQueryUsing()` (to a helper or a local model scope), and a row or bulk action's `->action()`, `->using()`, or `->before()` body (to the resource helper, or a `{Name}Action` class when the whole action is custom).

### Disable pagination only on a short relation table

> Extends: [Overview](#overview)

- Keep every table paginated; call `->paginated(false)` only on a relation table whose row count per owner a business rule bounds: a one-per-owner record (`unique('post_id')`), one row per value of an enum (`unique(['post_id', 'role'])`), or a count capped by a validation rule.

### Configure columns from the spec

> Extends: [Columns: Overview](#columns-overview)

- Give every column an explicit `->label()` in the app's language.
- Map the feature spec directly: `Sortable: Yes` → `->sortable()`, `Searchable: Yes` → `->searchable()`, `Hidden By Default: Yes` → `->toggleable(isToggledHiddenByDefault: true)`.
- Call `->searchable()` only on columns meaningful to free-text search, such as a document number, a code, or a name: at most three per table. A relationship column with its own `SelectFilter` is not also searchable.
- Set `->searchPlaceholder()` to exactly the searchable columns' labels joined with `' / '`; a table that searches through `->searchable(['name'])` names those columns the same way.
- Call `->defaultSort()` on every table with the column and direction the list is read in (`->defaultSort('published_at', 'desc')`, `->defaultSort('name', direction: 'asc')`); never call `->defaultKeySort(false)`, which drops the primary-key tie-breaker.
- Pass `'-'` to `->placeholder()` on every nullable column.

### Format timestamp and enum columns uniformly

> Extends:
>
> - [Columns: Text column](#columns-text-column)
> - [Enum tricks](advanced.md#enum-tricks)

- Add `created_at` and `updated_at` columns (plus `deleted_at` on a soft-deleting model), each with an explicit label, `->dateTime(format: 'd F Y')`, `->placeholder('-')`, `->sortable()`, and `->toggleable(isToggledHiddenByDefault: true)`.
- Format business date columns with `->date(format: 'd F Y')`.
- Render an enum column with `->badge()` only; its label and color come from the enum's `HasLabel` and `HasColor` (`advanced.md` → "Let every enum describe itself").

### Set external record IDs in monospace

> Extends: [Columns: Text column](#columns-text-column)

- Render a column holding an external system's record ID with `->fontFamily(FontFamily::Mono)`.

### Give every column type its filter

> Extends:
>
> - [Filters: Select filters](#filters-select-filters)
> - [Filters: Ternary filters](#filters-ternary-filters)

On top of the filters the spec requires:

- Enum column → `SelectFilter::make()->options(EnumClass::class)->searchable()`, even for two values.
- `boolean` column (`IconColumn::make()->boolean()`) → `TernaryFilter::make()->searchable()`. Never use a `TernaryFilter` for a string enum.
- Foreign key shown through dot notation (`category.name`) → a relationship `SelectFilter` with `->preload()->searchable()`, its options from an ordered, bounded query helper (`SelectRelationshipQueryHelper::orderedLimit()`, 20 options).
- Call `->searchable()` on every `SelectFilter`, however few its options.
- Never chain both `->options()` and `->relationship()` on one filter; when the relationship's title is a computed accessor, use `->options()` with `->getSearchResultsUsing()` and `->getOptionLabelUsing()` from the helper the form's `Select` uses.

### Filter business dates through the shared range helper

> Extends: [Filters: Custom filters](#filters-custom-filters)

Whether a business `date` or `datetime` column (not a timestamp or a `year`) gets a range filter is a spec decision. When it does, build it with the shared range helpers, never a hand-written `DatePicker` pair:

- A point in time (`published_at`) → a `from`/`until` range, from the date-range helper (`DateRangeFilterHelper::make('published_at', '<label>')`, or `::makeThroughRelationship()` for a related model's column).
- A column pair forming one period (`starts_at` + `ends_at`) → one combined `from`/`until` filter from the period-range helper, with overlap semantics: `start <= until AND end >= from`, where an empty side does not constrain.
- A nullable end (an ongoing period) → pass `endNullable: true`, giving `end >= from OR end IS NULL`.
- Hidden-by-default columns are not exempt.

### Combine mutually exclusive filter fields in one custom filter

> Extends: [Filters: Custom filters](#filters-custom-filters)

When a trigger field's value decides which of several mutually exclusive fields shows:

- Keep the trigger a standalone `SelectFilter`, made reactive with `->modifyFormFieldUsing(fn (Select $field) => $field->live()->afterStateUpdated(...))`.
- Put the exclusive fields in one custom `Filter` with its own `->form([...])`, never in separate top-level filters: a hidden top-level filter's wrapper still reserves space and pushes its siblings down.
- Cross filters with `../` state paths, confirmed in the source, not the docs: from the trigger `category` set `$set('../location.region_id', null)`; read it back with `$get('../category.value')`.
- Re-read the trigger inside the combined filter's `query()` and `indicateUsing()` (`$this->getLivewire()->getTableFilterState('category')['value'] ?? null`) and act only on a field that still matches it: `removeTableFilter()` resets only visible fields, so removing the trigger alone leaves stale hidden values filtering.
- In tests, assert `tableDeferredFilters.<filter>.<field>` for the reactive schema, and cover removing the trigger with `->call('loadTable')`, `->call('removeTableFilter', 'category')`, then `assertCanSeeTableRecords()` and `assertCanNotSeeTableRecords()`.

### Configure the filter modal the same way everywhere

> Extends: [Filters: Filter layout](#filters-filter-layout)

Whenever `->filters([...])` is not empty:

```php
$table
    ->filters([...])
    ->filtersLayout(FiltersLayout::Modal)
    ->filtersFormColumns(2)
    ->filtersFormWidth(Width::FourExtraLarge)
    ->filtersFormSchema(fn (array $filters): array => [...])
    ->persistFiltersInSession();
```

- Keep `->filtersFormColumns(2)`, even for a single filter.
- Size the modal with the width ladder (`actions.md` → "Size modals on a three-step width ladder"): `Width::FourExtraLarge`; `Width::SixExtraLarge` past four filters or with any combined period filter; `Width::Prose` for a single filter. When filters are hidden by record state, pass a closure that applies the ladder to the visible count.

### Group filters into sections

> Extends:
>
> - [Filters: Filter layout](#filters-filter-layout)
> - [Sections](schemas.md#sections)

```php
->filtersFormSchema(fn (array $filters): array => [
    Section::make()
        ->heading('Details')
        ->schema([
            ...FilterFormHelper::fields($filters, 'author_id', 'status'),
            ...FilterFormHelper::optionalFields($filters, 'trashed'),
        ])
        ->columns(2)
        ->columnSpanFull(),
]);
```

- Name the sections after the resource's infolist data tab labels; add no new taxonomy.
- Reference every filter key exactly once across the sections, the trashed filter included: an unreferenced filter never renders.
- Pass each section's filters through `FilterFormHelper::fields($filters, ...)` in `app/Filament/Helpers/`: the closure receives every visible filter as a schema component keyed by its name but typed only as `array`, and the helper returns them typed, throwing on a name the table shows no filter for, so a typo cannot drop a filter from the form.
- Pass a filter that a page may hide (the trashed filter on a read-only view page) through `FilterFormHelper::optionalFields($filters, ...)`, which leaves out a missing name instead of throwing.
- Add no `@phpstan-ignore` comment to a filter section; no rule here allows one.
- Leave the first section expanded; give every later one `->collapsible()->collapsed()`. Outside the import filling guide (`actions.md`), filter modals are the only place `->collapsed()` is used.
- Call `->columns(2)->columnSpanFull()` on every section, and `->columnSpanFull()` on the filter of a section that holds a single non-trashed filter.

### Place the trashed filter last

> Extends: [Filters: Filter layout](#filters-filter-layout)

- Give every soft-deleting table a `TrashedFilter` with `->searchable()`, as the last item of the first section.
- Never call `->columnSpanFull()` on it, unless it is the table's only filter.
- On a relation manager that can be read-only, hide it there (`->hidden(fn (RelationManager $livewire): bool => $livewire->isReadOnly())`) and spread its field into the section only when present (`array_key_exists('trashed', $filters) ? [$filters['trashed']] : []`): Filament leaves a hidden filter out of `$filters`.

### Size a single-filter table for one field

> Extends: [Filters: Filter layout](#filters-filter-layout)

- With exactly one filter of any type, call `->columnSpanFull()` on it and `->filtersFormWidth(Width::Prose)` on the table.

### Group row actions in one menu

> Extends:
>
> - [Actions](#actions)
> - [Grouping actions](actions.md#grouping-actions)

```php
$table
    ->recordActions([
        ActionGroup::make([
            ViewAction::make(),
            EditAction::make(),
            DeleteAction::make(),
        ])->icon(Heroicon::Bars3),
    ]);
```

- Wrap a table's row actions in one `ActionGroup` with `->icon(Heroicon::Bars3)`.
- Build the row action group and the trashed filter of a hub's child tables through one shared table helper (`{Hub}/Helpers/{Hub}RelationTableHelper.php` with `recordActionGroup()` and `trashedFilter()`), taking a module's own delete, force-delete, or restore action as an optional argument.

### Chunk every bulk action and authorize per record where the policy reads it

> Extends: [Actions](#actions)

Filament loads every selected record unless told to chunk, and authorizes a bulk action only against the `deleteAny`, `forceDeleteAny`, or `restoreAny` ability.

- Call `->chunkSelectedRecords(100)` on every bulk action (`DeleteBulkAction`, `ForceDeleteBulkAction`, `RestoreBulkAction`), including one built in a helper.
- Call `->authorizeIndividualRecords()` on every bulk action of a model whose policy reads the record in `delete()`, `forceDelete()`, or `restore()`; without it a selected record the actor may not touch is processed anyway. Test it with a selection mixing an allowed and a denied record.

### Offer no bulk actions on a hard-deleting table

> Extends:
>
> - [Actions](#actions)
> - [Delete action](actions.md#delete-action)

- On a table whose model does not soft-delete, pass `->toolbarActions([])` and delete one record at a time through the resource's `Delete{Model}Action`, which refuses a record still referenced (`actions.md` → "Guard deletes that break relational integrity").
- Put a soft-deleting table's bulk actions in one `BulkActionGroup`.

### Explain a refused bulk record with its reason

> Extends: [Actions](#actions)

A bulk action's default loop counts a record its model guard refuses as a bare failure, so the operator does not learn why it was skipped. `->missingBulkProcessingFailureNotificationMessage()` is no fix: it gives the guard's reason to every failure reported without a message, so a record that failed on a database error is explained as refused.

- When a model guard can refuse a record (a `deleting` or `restoring` listener returning `false`, or a guard throwing a domain exception), build the row action and its bulk counterpart in one resource helper (`{Resource}/Helpers/RestoreHelper.php` with `restoreAction()` and `restoreBulkAction()`; `DeleteHelper.php` with `deleteAction()` and `deleteBulkAction()`).
- Set the bulk action's `->using()` to one shared helper that processes the selection one record at a time and calls `->reportBulkProcessingFailure('<key>', fn (int $failureCount): string => ...)` with the resource's reason only for a record the guard refused; any other exception stays `->reportBulkProcessingFailure()` without a message, and is reported. Never give the reason through `->missingBulkProcessingFailureNotificationMessage()`.
- For a guard that throws, the shared helper catches only the guard's exception, retries the refused records while a pass still lets one through (a selected record may stand in another's way), and reports each record still refused once.

### Set the empty state heading

> Extends: [Empty state](#empty-state)

- Call `->emptyStateHeading()` on every table with a sentence in the app's language naming the entity ("No posts found.").
