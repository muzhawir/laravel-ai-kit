---
name: resources
description: "Rules for resource classes, their list, create, edit, and view pages, deleting records, relation managers, nested and singular resources, global search, resource widgets, and custom resource pages."
paths:
    - "app/Filament/Resources/**/*Resource.php"
    - "app/Filament/Resources/**/Pages/*.php"
    - "app/Filament/Resources/**/RelationManagers/*.php"
    - "app/Filament/**/Helpers/*.php"
    - "app/Filament/**/Concerns/*.php"
    - "app/Policies/*.php"
references:
    - https://filamentphp.com/docs/5.x/resources/overview.md
    - https://filamentphp.com/docs/5.x/resources/listing-records.md
    - https://filamentphp.com/docs/5.x/resources/creating-records.md
    - https://filamentphp.com/docs/5.x/resources/editing-records.md
    - https://filamentphp.com/docs/5.x/resources/viewing-records.md
    - https://filamentphp.com/docs/5.x/resources/deleting-records.md
    - https://filamentphp.com/docs/5.x/resources/managing-relationships.md
    - https://filamentphp.com/docs/5.x/resources/nesting.md
    - https://filamentphp.com/docs/5.x/resources/singular.md
    - https://filamentphp.com/docs/5.x/resources/global-search.md
    - https://filamentphp.com/docs/5.x/resources/widgets.md
    - https://filamentphp.com/docs/5.x/resources/custom-pages.md
    - https://filamentphp.com/docs/5.x/resources/code-quality-tips.md
---

# Resources

## Overview

> References: https://filamentphp.com/docs/5.x/resources/overview.md

- Import `Filament\Forms\Components\TextInput`, `Filament\Actions\EditAction`, `Filament\Schemas\Schema`, `Filament\Tables\Table`.
- Expect relation managers to display only on the Edit and View pages; a simple (modal) resource has neither page, so it has no `getRelations()` method.
- Expect deleted records to be out of reach in the app by default; generate the resource with `--soft-deletes` to add restoring, force-deleting, and filtering trashed records.
- Set `$recordTitleAttribute` on the resource (a column, or an Eloquent accessor name) for features like global search, which require it.
- Expect `->hiddenOn()` and `->visibleOn()` in an action modal form to match the mounted action name, not necessarily the resource page's operation (`edit` for a default `EditAction` modal, `updateAuthor` for `EditAction::make('updateAuthor')`, `manage.edit` for an `edit` action nested inside a `manage` action), and to match the entire operation only, so `->hiddenOn(Operation::Edit)` does not match `manage.edit`.
- Keep a child navigation item (`$navigationParentItem` or `getNavigationParentItem()`) in the same navigation group as its parent: when the parent has a navigation group, define that group on the child too, whether the parent is referenced by class or by label, or the parent item cannot be identified.
- Pass the record (an Eloquent model or an ID) in the second argument of `getUrl()` for a page whose URL uses a parameter like `record`, e.g. `CustomerResource::getUrl('edit', ['record' => $customer])`.
- Pass `tableAction` and `tableActionRecord` as URL parameters of `getUrl()` to link to a table action's modal, or `action` for a page action such as a header `CreateAction`.
- Expect `getUrl()` to generate a URL within the current panel; pass the panel ID to its `panel` argument for a resource of another panel.
- Override `getEloquentQuery()` to constrain the resource's list table, record pages, and global search, since all three start their queries with it.
- Expect Filament to observe every global scope registered on the model by default; to reach records a scope hides, such as soft-deleted ones, override `getEloquentQuery()` with `->withoutGlobalScopes()`, passing the scopes to remove or none to remove all.
- Expect the actions that link to a page you delete from `getPages()` to stay and open a modal instead (e.g. `CreateAction` on the List page, `EditAction` on the table or View page, `ViewAction` on the table or Edit page); delete those actions as well to remove their buttons.
- Expect Filament to observe the model's registered policy: `viewAny()` hides the resource from the navigation menu and blocks every one of its pages (return `true` from it for the resource to appear), `create()` controls creating, `update()` editing, `view()` viewing, `delete()`, `forceDelete()`, and `restore()` the single-record actions, and `reorder()` reordering records in a table.
- Expect bulk actions to check only `deleteAny()` (`DeleteBulkAction`), `forceDeleteAny()` (`ForceDeleteBulkAction`), or `restoreAny()` (`RestoreBulkAction`), never `delete()`, `forceDelete()`, or `restore()` per record; call `->authorizeIndividualRecords()` on the bulk action to check the single-record method for each record, and expect every record that fails it to be left unprocessed.
- Expect Filament to allow an operation by default when its model policy or policy method is missing, unless a Gate before callback denies it; define every required policy method, or enable strict authorization to detect missing policies and methods.
- Never rely on `viewAny()` to limit the records of the resource's table: it controls resource access only; add query restrictions for records the user must not see.
- Authorize custom actions and inline editable columns yourself, even in strict authorization mode.
- Expect every Livewire request to re-query the page's `$record` through the resource query and repeat the page's authorization checks (edit and view pages check `update()` and `view()`), with every global scope the resource query removes still removed.
- Authorize the owner record of a `ManageRelatedRecords` page yourself in its `canAccess()` method: the page checks access only to the related resource or model.
- Authorize every additional model property you add to a page yourself: Filament neither re-queries nor authorizes it.
- Set `$shouldSkipAuthorization` to `true` only when you enforce equivalent authorization yourself: it bypasses the resource's policy checks, in strict authorization mode too, and panel authentication and tenant scoping do not replace operation-level authorization.
- Expect every model attribute not listed in the model's `$hidden` to be exposed to JavaScript (Livewire model binding); to remove one from the Edit and View pages, `unset()` it in `mutateFormDataBeforeFill()`.
- Expect only attributes with a form field to be editable by the user, although others are visible in JavaScript; this is not a mass assignment issue.
- Add every column holding binary data that is not valid UTF-8 (such as `geometry`, `point`, or `blob`) to the model's `$hidden` array: this is required, because the value cannot be serialized to JSON and the page fails to load, often with a blank screen and no error in the Laravel log; expose the value through an accessor when you need to work with it.

## Listing records

> References: https://filamentphp.com/docs/5.x/resources/listing-records.md

- Import `Filament\Schemas\Components\Tabs\Tab`.
- Group any `orWhere()` conditions of a tab's `->modifyQueryUsing()` or the List table's `->modifyQueryUsing()` inside a `where()` callback, so the query's other conditions still apply.
- Expect the array keys returned by `getTabs()` to identify the tabs and to be persisted in the URL's query string.
- Return the `->badge()` value from a function when using `->lazyLoadedBadge()`: a raw value such as `badge(Customer::query()->count())` runs its query immediately when the tab is built, defeating lazy loading.
- Expect the active tab's query to be applied when a table record is resolved for an interaction (e.g. an action button), so a record whose state left the tab fails to resolve; call `->excludeQueryWhenResolvingRecord()` on the tab to skip its query during record resolution.
- Never make tabs your only tenant or ownership restriction, since the client controls them: apply mandatory restrictions in the resource's `getEloquentQuery()` or the table's `->modifyQueryUsing()`, authorize operations separately, and never let `->excludeQueryWhenResolvingRecord()`, which only changes record resolution, remove your application's authorization boundary.
- Expect users to access the List page only when the model policy's `viewAny()` returns `true`, and `reorder()` to control reordering records.

## Creating records

> References: https://filamentphp.com/docs/5.x/resources/creating-records.md

- Import `Filament\Resources\Pages\CreateRecord`, `Filament\Notifications\Notification`.
- Expect "create and create another" to clear all form data by default; override `preserveFormDataWhenCreatingAnother()` on the Create page and return the part of `$data` to keep (the whole `$data` to keep everything).
- Name a lifecycle hook defined in a trait after the hook with the trait's name as suffix (e.g. `afterCreateHandlesDrafts()`); expect the page's own hook to run first, then each trait hook, including hooks of traits used by other traits, and never call trait hooks from the page's own hook, since they are called automatically.
- Expect users to access the Create page only when the model policy's `create()` returns `true`.
- Expect a wizard added with the `HasWizard` trait and `getSteps()` to change only the Create page: the Edit page still uses the form defined within the resource.
- Pass `->formId('form')` to `getCreateFormAction()` when moving the "Create" button into `getHeaderActions()`, so the action submits the page's form, whose `<form>` ID is `form`.

## Editing records

> References: https://filamentphp.com/docs/5.x/resources/editing-records.md

- Import `Filament\Actions\Action`, `Filament\Resources\Pages\EditRecord`, `Filament\Notifications\Notification`.
- Pass `refreshFormData()` the narrowest form state paths you need rather than refilling the entire form: other fields keep their unsaved edits unless your customization code changes them, but refreshing a parent path or relationship field can replace unsaved changes within it.
- Expect `refreshFormData()` to run `mutateFormDataBeforeFill()` and the fields' hydration callbacks but not the page's `beforeFill()` or `afterFill()` hooks, and to use the page's current record instead of a fresh database query; when the record was updated elsewhere, call `$this->getRecord()->refresh()` first, or relationship fields may reuse relationships already loaded on the record.
- Expect the form's relationships to be saved before `handleRecordUpdate()` is called, including deleting files removed from Spatie Media Library fields and rich editor file attachments stored in the media library that the content no longer uses; when `handleRecordUpdate()` halts or throws an exception, these changes are undone only when database transactions are enabled and the transaction is rolled back, and deleted files are never restored. Expect `$this->halt()` to commit the transaction and `$this->halt(true)` to roll it back; to halt before any relationships are saved, halt from `beforeSave()`, `mutateFormDataBeforeSave()`, or an earlier hook.
- Expect users to access the Edit page only when the model policy's `update()` returns `true`, and to delete the record from it only when `delete()` returns `true`.
- Pass `->formId('form')` to `getSaveFormAction()` when adding the "Save" button to `getHeaderActions()`, so the action submits the page's form, whose `<form>` ID is `form`.
- Register every additional Edit page in the resource's `getPages()` method.

## Viewing records

> References: https://filamentphp.com/docs/5.x/resources/viewing-records.md

- Import `Filament\Schemas\Schema`.
- Expect the View page to display the record's data in a disabled form by default; define an `infolist()` method on the resource to display an infolist instead.
- Register every View page you add, the first or another one, in the resource's `getPages()` method.
- Pass `refreshFormData()` the form state paths to refresh on a View page (other fields keep their state unless your customization code changes it), and call `$this->getRecord()->refresh()` first when the record was updated elsewhere, since `refreshFormData()` uses the page's current record.
- Expect users to access the View page only when the model policy's `view()` returns `true`.
- Expect a View page to show every relation manager defined in the resource unless it defines `getAllRelationManagers()`, which sets the relation managers of that page.

## Deleting records

> References: https://filamentphp.com/docs/5.x/resources/deleting-records.md

- Import `Filament\Actions\DeleteAction`.
- Update the resource when adding soft-deletes to an existing one: add `TrashedFilter` to the table's filters, `ForceDeleteAction` and `RestoreAction` (beside `DeleteAction`) to its record actions when records are deleted from the table, `ForceDeleteBulkAction` and `RestoreBulkAction` to its bulk actions, and override `getRecordRouteBindingEloquentQuery()` to remove `SoftDeletingScope` with `->withoutGlobalScopes()`; then add `DeleteAction`, `ForceDeleteAction`, and `RestoreAction` to the Edit page's `getHeaderActions()` if it has one.
- Expect records to be bulk-deletable in the resource table by default; add `DeleteAction` to the table's `->recordActions()` to delete single records from the List page.
- Expect users to delete a record only when the model policy's `delete()` returns `true`, and to bulk-delete only when `deleteAny()` returns `true`: bulk deletion checks `deleteAny()`, not `delete()` per record; to check `delete()` for each record individually, call `->authorizeIndividualRecords()` on the `DeleteBulkAction`.
- Expect the `forceDelete()` and `restore()` policy methods to guard force-deleting and restoring a single soft-deleted record, and only `forceDeleteAny()` and `restoreAny()`, never the single-record methods per record, to guard the bulk force-delete and bulk restore.

## Managing relationships

> References: https://filamentphp.com/docs/5.x/resources/managing-relationships.md

- Import `Filament\Tables\Table`, `Filament\Actions\AttachAction`, `Filament\Actions\AssociateAction`, `Filament\Forms\Components\TextInput`.
- Match the tool to the relationship type: relation managers for `HasMany`, `HasManyThrough`, `BelongsToMany`, `MorphMany`, and `MorphToMany`; a select or checkbox list for `BelongsTo`, `MorphTo`, and `BelongsToMany`; a repeater for `HasMany` and `MorphMany`; a layout component's `->relationship()` for `BelongsTo`, `HasOne`, and `MorphOne`.
- Use a repeater for a relationship only when the related model has few fields; otherwise the form gets very long.
- Expect a layout component with `->relationship()` to load and save every field inside it on the related model instead of the owner's model, and to create the related record when it does not exist.
- Register every relation manager in the resource's `getRelations()` method.
- Expect relation managers on the View page to hide every action that modifies the relationship (create, edit, delete) by default ("read-only mode"); override `isReadOnly()` to return `false` on one relation manager, or call `->readOnlyRelationManagersOnResourceViewPagesByDefault(false)` on the panel for all of them.
- Expect deleted records to be out of reach in a relation manager by default; to add soft-delete handling to an existing one, remove `SoftDeletingScope` in the table's `->modifyQueryUsing()` with `->withoutGlobalScopes()`, and add `TrashedFilter`, `ForceDeleteAction`, `RestoreAction`, `ForceDeleteBulkAction`, and `RestoreBulkAction` beside the delete actions.
- List every pivot attribute a relation manager's table or form uses in the `withPivot()` method of both the relationship and its inverse relationship.
- Expect Filament to exclude the `$hidden` attributes of a custom pivot model, and their `pivot_` aliases, from automatically filled action forms and relationship repeater state, together with any related model attribute of the same name, even when it is not hidden on the related model; the values remain readable in PHP and can still be displayed by infolist entries.
- Authorize edits of a hidden pivot attribute separately: `$hidden` controls serialization, not write authorization, so a hidden pivot field is not prefilled, but its validated, dehydrated submitted value can still be saved (its pivot attribute is not updated when the field is absent from the submitted schema state).
- Use `AttachAction`, `DetachAction`, and `DetachBulkAction` only for `BelongsToMany` and `MorphToMany` relationships, and `AssociateAction`, `DissociateAction`, and `DissociateBulkAction` only for `HasMany` and `MorphMany` relationships.
- Expect `AssociateAction`, `AttachAction`, `DetachAction`, `DissociateAction`, and their bulk variants to only check the relation manager's `isReadOnly()` state and to consult no model policy method by default; to authorize them in a relation manager or relation page, override its `getAssociateAuthorizationResponse()`, `getAttachAuthorizationResponse()`, `getDetachAuthorizationResponse()`, `getDetachAnyAuthorizationResponse()`, `getDissociateAuthorizationResponse()`, or `getDissociateAnyAuthorizationResponse()` method, or use `->authorize()` on the action.
- Expect the bulk delete, force-delete, and restore actions to call `deleteAny()`, `forceDeleteAny()`, and `restoreAny()` once for the whole batch; when a bulk action needs per-record authorization, call `->authorizeIndividualRecords('ability')` on it, accepting the extra query cost.
- Expect the attach and associate modal select options to load from the database via AJAX as the user searches, by default; call `->preloadRecordSelect()` on `AttachAction` or `AssociateAction` to load them when the form first loads.
- Group any `orWhere()` conditions of an `AttachAction` or `AssociateAction` `->recordSelectOptionsQuery()`, or of the table's `->modifyQueryUsing()`, inside a `where()` callback, so the query's other conditions still apply.
- Expect `AttachAction` and `AssociateAction` options to be searched only in the table's `->recordTitleAttribute()` by default; pass more columns to `->recordSelectSearchColumns()` to search across them, and specify search columns for those actions when the table uses `->recordTitle()` instead of `->recordTitleAttribute()`.
- Use the default select dropdown, not `->tableSelect()`, to attach records of a `BelongsToMany` relationship with a custom related key: the modal table identifies records by their primary key, so `->tableSelect()` does not support such a relationship.
- Never treat the query of a `->tableSelect()` table in the attach modal (its `->modifyQueryUsing()`, filters, or table arguments) as a security boundary: it only affects which records are displayed, and a user who tampers with the submitted modal state can attach an excluded record; restrict attachable records with `->recordSelectOptionsQuery()`, against which Filament resolves the submitted record and rejects records outside it.
- Expect a record to be attachable only once by default; to allow duplicates, set up a primary `id` column on the pivot table, list `id` in the `withPivot()` method of both the relationship and its inverse relationship, and call `->allowDuplicates()` on the table.
- Expect `DetachBulkAction` by default to load all selected Eloquent records into memory before detaching them one by one, so that individual records can be authorized with a model policy (e.g. `->authorizeIndividualRecords('delete')`) and pivot model events (such as `deleting` and `deleted` in a pivot model observer) run; pass a chunk size to `->chunkSelectedRecords()` to reduce memory use when detaching many records, and call `->fetchSelectedRecords(false)`, which avoids fetching the related models, only when you do not require individual record policy authorization.
- Expect `DetachBulkAction`, when a pivot primary key is configured in `withPivot()`, to first resolve the keys admitted by the selected table query, then detach default pivot rows in batches, while custom pivot models may still be loaded and deleted individually to preserve their model events.
- Expect `DissociateBulkAction` by default to load all selected Eloquent records into memory before dissociating them one by one, so that individual records can be authorized with a model policy (e.g. `->authorizeIndividualRecords('update')`) and model events (such as `updating` and `updated` in a model observer) run; pass a chunk size to `->chunkSelectedRecords()` to reduce memory use when dissociating many records, and call `->fetchSelectedRecords(false)`, which dissociates the records directly in the database without fetching them into memory, only when you require neither individual record policy authorization nor model events.
- Enforce tenant, ownership, and every other owner-record restriction in `canViewForRecord()`, using your application's authoritative query and policy: on every Livewire request Filament runs `canViewForRecord()` but leaves `$ownerRecord` to Livewire's native model restoration, without reapplying the model's global scopes or the parent resource's query or running the owner record's policy, and a request to the relation manager does not reauthorize the parent page.
- Expect a relation manager to be visible by default when the related model policy's `viewAny()` returns `true`; override `canViewForRecord()` to decide per owner record and page, which Filament also checks before `mount()` (lazy loading included) and before later Livewire updates, answering 403 when denied; expect resource pages to filter out denied relation managers, including managers in relation groups, before mounting them.
- Keep sensitive work out of a relation manager's `boot()` and lazy `placeholder()` methods, which can run before the `canViewForRecord()` check, or authorize that work separately.
- Use the fluent `->lazyLoadedBadge()` to lazy load the badge of a `RelationGroup`; the `$isBadgeLazyLoaded` property and `isBadgeLazyLoaded()` method apply to a relation manager.
- Update existing `?relation=` links that used reindexed keys to match the keys in `getRelations()`, since numeric relation manager keys are now preserved with `getContentTabPosition()`.
- Expect tabs from `getRelationManagerTabComponent()` to keep their usual authorization, badges, configuration, and lazy loading, a relation group to yield one tab containing its authorized managers, and the helper to return `null` for unavailable managers, so their tabs are omitted.
- Expect the array order of `getTabComponents()` to control the tab order instead of `getContentTabPosition()`; keep the empty key (`''`) for the standard form or infolist tab, choose unique keys, and keep existing relation manager keys, since keys are used in the URL.
- Use a View page for view-only access: an Edit page still requires edit permission, including on read-only tabs.
- Key the relation manager tabs you place in a `$tabs` array by their registered manager keys when appending the rest with `$this->getRelationManagerTabComponents(except: array_keys($tabs))`, so those managers are excluded from the remaining tabs.
- Keep the property name `$activeRelationManager` unchanged when redeclaring it with Livewire's `Url` attribute to change the tab query string key, and expect existing `?relation=` links to no longer select a tab on that page.
- Fill a separately submitted form of a content tab in `mount()` after `parent::mount($record)`, and use `$this->preferencesForm->getState()` (its named form) in its submit handler to validate and save its data independently of the resource form.
- Authorize custom saves of a tab's submit handler in your application: hiding the tab does not protect its submit handler.
- Expect a relation manager or relation page that reuses a resource through `$relatedResource` to still query the configured relationship, not the resource's `getEloquentQuery()`; apply additional record constraints with the table's `->modifyQueryUsing()`: those constraints determine which records are available, while resource authorization methods and model policies determine which operations are allowed.
- Never rely on the table's `->modifyQueryUsing()` to limit which records `AttachAction` or `AssociateAction` offer: it scopes only records already in the relationship (the listing and row actions such as `DetachAction`, `DissociateAction`, and bulk actions); scope attachable and associable records with `->recordSelectOptionsQuery()` on the action, which rejects records outside it even when the modal state is tampered with.
- Add a primary `id` column to the pivot table and list it in the relationship's `withPivot()` method when the pivot table can hold more than one row for the same pair of records and `->modifyQueryUsing()` hides some of them, or when `wherePivot()` hides rows of a relationship that uses a custom pivot model with `using()`: without a pivot key, editing or detaching a row updates or deletes every pivot row for that pair of records, the hidden ones included.
- Register a `ManageRelatedRecords` relation page in the resource's `getPages()` method; never generate a relation manager with `make:filament-relation-manager` or register it in `getRelations()` for it.
- Expect `#[Locked]` on a relation manager's public property to prevent client-side changes to the configuration passed to it through `make()` in `getRelations()`.
- Expect relation managers to be lazy-loaded by default, loading only when visible on the page; set `$isLazyLoaded` to `false` to disable it.
- Return only a custom Blade view or trusted HTML from a relation manager's `getLoadingPlaceholder()`; Filament keeps the outer loading section and its accessible loading announcement.
- Expect relation managers not to consume page action links by default; override `getDefaultActionUrlIdentifier()` to return a stable identifier, unique for each embedded instance, and expect relation manager and action authorization to still apply, with the record required to resolve through the manager's table query or relationship.

## Nested resources

> References: https://filamentphp.com/docs/5.x/resources/nesting.md

- Give every nested resource a relation manager or relation page on its parent resource whose rows link to the nested resource (its `$relatedResource` property), since users reach the nested resource only through it; the nested resource points back with `$parentResource`.
- Expect `$relatedResource` to let the relation manager or relation page reuse the nested resource's form, infolist, table configuration, and labels, but not to apply the resource's `getEloquentQuery()` to its table, which still queries the configured relationship; add record constraints with the table's `->modifyQueryUsing()`.
- Expect access to a nested resource to require access to it and to every ancestor resource (by default the `viewAny()` method of each resource's model policy), checked on the initial page load and again on every subsequent Livewire request.
- Expect operations on nested records to be authorized only by the nested resource's policy: editing a lesson requires `update()` on the lesson but neither `view()` nor `update()` on its course.
- Expect relation managers and relation pages that set `$relatedResource` to also delegate action authorization to that resource.
- Expect the records in a nested resource URL to have to belong to the configured relationship chain: authorization decides access to each resource, relationship scoping that the requested records belong to one another.
- Remove the `$parentResource` property before defining `getParentResourceRegistration()` to set relationship names that do not follow the naming convention, e.g. `CourseResource::asParent()->relationship('lessons')->inverseRelationship('course')`.
- Register the relation manager that lists a nested resource under its relationship name as the key in `getRelations()` (e.g. `'lessons' => LessonsRelationManager::class`) when it is amongst other relation managers, since Filament redirects back from the nested resource assuming that key.
- Expect the nested resource's index URL to use the parent resource page whose key matches the kebab-cased relationship name; pass another key to `->page()` in `getParentResourceRegistration()` when the relation page is registered under it, and expect a fall back to the parent resource's view, edit, or index page when the configured page is not registered.

## Singular resources

> References: https://filamentphp.com/docs/5.x/resources/singular.md

- Use a custom page with a form to manage a single record without a resource table; for a "Settings" or "Profile" page, prefer the Spatie Settings plugin and Filament's Profile features, which require less code.
- Authorize access to a singular custom page and its create or update operation yourself, and apply every tenant or ownership restriction your application requires to its query: custom pages do not automatically apply resource policies.

## Global search

> References: https://filamentphp.com/docs/5.x/resources/global-search.md

- Import `Filament\Panel`, `Filament\Actions\Action`.
- Set `$recordTitleAttribute` on a resource to enable global search on its model, and expect global search to be enabled automatically once it is set; call `->globalSearch(false)` on the panel to keep the title attribute without global search.
- Override `getGlobalSearchResultDetails()` to display details below a result's title, and override `getGlobalSearchEloquentQuery()` to eager-load (`->with()`) every relationship it reads, since those relationships are otherwise lazy-loaded, with poor results performance.
- Expect a result to link by default to the View page when it exists and the user has view permission, else to the Edit page when it exists and the user has edit permission, else to the List page targeting the `view` or `edit` table action, and to be excluded when the user has neither permission; that fallback requires a registered List (`index`) page whose matching table action opens a modal, otherwise override `getGlobalSearchResultUrl()` to provide the URL.
- Override `getGlobalSearchResultUrl()` on a nested resource to provide a URL with the required parent record parameters; expect nested resource records to be excluded from global search results by default.
- Apply the parent resource's query to a nested resource's `getGlobalSearchEloquentQuery()` (e.g. `->whereIn('course_id', CourseResource::getRecordRouteBindingEloquentQuery()->reorder()->select('courses.id'))`), and constrain a parent that is itself nested by the grandparent resource's query in the same way: global search includes a nested resource only when the user can access every parent resource, but queries its records with only the nested resource's own `getGlobalSearchEloquentQuery()`, not the `getRecordRouteBindingEloquentQuery()` its pages use to resolve each parent record, so results belonging to parent records the parent resource hides still appear and their URLs fail to load.
- Expect global search to return up to 50 results per resource by default; set `$globalSearchResultsLimit` on the resource to change it.
- Expect only resources that set `$isGloballySearchable` to `true` to be searched after `->globalSearchResourceOptIn()` is called on the panel, even when others have a title attribute.
- Expect global search to split the search term into words and search each separately by default, which can hurt performance on large datasets; set `$shouldSplitGlobalSearchTerms` to `false` on the resource to disable it.

## Using widgets on resource pages

> References: https://filamentphp.com/docs/5.x/resources/widgets.md

- Import `Filament\Widgets\StatsOverviewWidget\Stat`.
- Register every resource widget in the resource's `getWidgets()` method, and display it on a page through that page's `getHeaderWidgets()` (above the content) or `getFooterWidgets()` (below).
- Query and authorize the records of a widget's model properties, including `$record` (declared `#[Locked]` on an Edit or View page widget) and `$parentRecord`, before using them, with every tenant or ownership restriction: Filament leaves them to Livewire's native restoration without reapplying global scopes, the resource query, or a policy, a request to the widget does not reauthorize the parent page, and the widget's `canView()` controls access to the widget, not its records.
- Add the `ExposesTableToWidgets` trait to the List page, then the `InteractsWithPageTable` trait to the widget with `getTablePage()` returning that page class, before reading table data with `$this->getPageTableQuery()` or `$this->getPageTableRecords()`.
- Add query restrictions for records that must not be included in a widget's data: `InteractsWithPageTable` uses the page's table query, not each record's `view()` policy; for nested resources, parent binding and ancestor resource access checks do not replace parent-record policy checks, and the trait does not protect other uses of model properties on the widget.
- Read `$this->tableRecordsCount` for the total count of the table query without executing an additional count query.
- Expect `#[Locked]` on a widget's public property to prevent client-side changes to the configuration passed to it through `make()` on a resource page.

## Custom resource pages

> References: https://filamentphp.com/docs/5.x/resources/custom-pages.md

- Register every custom resource page to a route in the resource's static `getPages()` method.
- Register hard-coded route segments before wildcard ones in `getPages()`: the order matters, and a wildcard segment defined first is matched by Laravel's router first.
- Resolve the record from the URL in `mount()` with `$this->resolveRecord($record)` and store it in `$this->record` on a custom page using the `InteractsWithRecord` trait, and define `{record}` in its `getPages()` route path.

## Code quality tips

> References: https://filamentphp.com/docs/5.x/resources/code-quality-tips.md

- Import `Filament\Schemas\Schema`, `Filament\Forms\Components\TextInput`.

---

## Project Conventions

### Pick one of four resource shapes

> Extends:
>
> - [Overview](#overview)
> - [Managing relationships](#managing-relationships)
> - [Nested resources](#nested-resources)

Other rule files cite these letters; keep them.

| Pattern | Use for | Files under `app/Filament/Resources/{Plural}/` |
| --- | --- | --- |
| A — simple (modal) | Standalone model without children | `{Name}Resource.php` delegating to `Schemas/{Name}Form.php`, `Schemas/{Name}Infolist.php`, `Tables/{Plural}Table.php` like B; `Pages/Manage{Plural}.php` |
| B — standard | Model whose children are managed inline, or whose forms need full pages | `{Name}Resource.php` delegating to `Schemas/{Name}Form.php`, `Schemas/{Name}Infolist.php`, `Tables/{Plural}Table.php` (each a `public static function configure()`); `Pages/{List,Create,View,Edit}{Name}.php`; `RelationManagers/` and `Resources/{ChildPlural}/` when it has children |
| C — nested | Child of a regular parent (`$parentResource` set) | `Resources/{ChildPlural}/` inside the parent's folder, delegating to `Schemas/` and `Tables/` like B, with only `Pages/Create{Name}.php` and `Pages/Edit{Name}.php` |
| D — hub child | Child of the one designated hub model | A C-shaped nested resource plus `Pages/View{Name}.php`, and `{HubPlural}/RelationManagers/{ChildPlural}RelationManager.php`; the hub renders its many relation managers as combined tabs |

- Keep every form, infolist, and table component out of the resource class in every pattern, its `form()`, `infolist()`, and `table()` each one line returning `{Class}::configure($schema)` or `{Class}::configure($table)`: the panel runs every resource class when it boots, so every test executes it and a change to it reruns nearly the whole suite under test impact analysis, while a `Schemas/` or `Tables/` class reruns only the tests that render it. `tests/Feature/Filament/Resources/ResourceClassTest.php` enforces this: it reads every resource class and fails on any form, infolist, or table column component namespace in it.
- Add `Actions/`, `Helpers/`, and `Concerns/` to any pattern only when used.
- Never make a plain pivot without extra attributes a resource; use `belongsToMany()`.
- Reach C and D children only through a thin relation manager on the parent; D differs in that hub-wide traits and helpers (tabs, View-page actions, import and export) apply to every child.

### Label every resource in the app's language

> Extends: [Overview](#overview)

- Set `$modelLabel`, `$pluralModelLabel`, and `$navigationLabel` on every resource, nested ones included, even when they would match the generated defaults.

### Confirm a single-active-record switch

> Extends:
>
> - [Creating records](#creating-records)
> - [Editing records](#editing-records)

For "exactly one active record per owner" (one current position, one primary address):

- Auto-correct in the model instead of rejecting: in `booted()`, `creating` forces an owner's first record active, and `saving` deactivates the owner's other active records with a query-builder `update()` (no Eloquent events) before the row is written. Reject only unmarking the active record without a replacement.
- Confirm the switch in a modal through a `Confirms{X}Switch` trait used by the Create and Edit pages: it defines `confirm{X}SwitchAction(): Action`, and on conflict in `beforeCreate()` or `beforeSave()` calls `$this->mountAction('confirm{X}Switch')` then `$this->halt()`. The action's `->action()` sets an `{x}SwitchConfirmed` flag and re-runs `create()` or `save()`, which then skips the check.
- Declare the flag `#[Locked]`, so the browser cannot set it to skip the modal, and reset it in a `finally` after the re-run, so a later save on the same page asks again.
- Resolve the owner the check uses from the parent route (create) or the record (edit), never from the form state.
- Give that action `->requiresConfirmation()`, `->modalIcon()` with `->modalIconColor('warning')`, `->modalWidth(Width::Prose)`, and a description of the actual consequence.
- Never add a standalone "set active" action or a persistent-notification-plus-event flow; the form's toggle and this modal are the whole feature.
- Keep deleting the active record blocked in the model (`actions.md` → "Block a delete in the layer that owns the rule").

### Keep relation managers thin

> Extends:
>
> - [Managing relationships](#managing-relationships)
> - [Nested resources](#nested-resources)

- Declare only `$relationship`, `$relatedResource = {Child}Resource::class`, and a `table()` that sets `->headerActions()` (plus `canViewForRecord()` under "Chain an owner-record visibility check to the policy"); columns, filters, row and toolbar actions, `->lazyLoaded()`, and the empty state are inherited from the related resource's table.
- Put every record constraint the child's relation manager must apply in the related resource's `Tables/` class through `->modifyQueryUsing()`, which the relation manager inherits, never only in the child resource's `getEloquentQuery()`: the relation manager's table queries the owner's relationship and never applies that query.
- Never re-declare `->recordActions()` or `->toolbarActions()` on a relation manager.
- Key every relation manager in the parent's `getRelations()` by its relationship name, also when it is the parent's only one (`'comments' => CommentsRelationManager::class`), so adding a second one never breaks the redirect back from the nested resource.
- Put `CreateAction::make()` first in `->headerActions()`, followed by the shared import/export group when the child has import and export (`actions.md` → "Import and export through one shared library").
- Hide `CreateAction` once a one-to-one child exists or a per-parent limit is reached, checking existence through the shared soft-delete-aware helper (`actions.md` → "Guard deletes that break relational integrity"), and back every hidden `CreateAction` on the server, since hiding it does not stop a direct visit: the child's Create page aborts `mount()` with 404 through the same check, or halts the save for a per-parent limit. Set `protected static bool $canCreateAnother = false` on a one-to-one child's Create page.
- On a hub, allow row edit and delete on the View page through one shared trait that keeps Filament's read-only mode but overrides `getDefaultActionAuthorizationResponse()` to let `EditAction` and `DeleteAction` through their policy checks; create, restore, force delete, import, and bulk actions stay on the Edit page.

### Chain an owner-record visibility check to the policy

> Extends:
>
> - [Managing relationships](#managing-relationships)
> - [Nested resources](#nested-resources)

Hiding the tab does not stop a direct visit to the nested resource's pages or an import into it.

- Override `canViewForRecord()` only to hide a relation manager by its owner record (a status, a type), and return the owner check `&&` `parent::canViewForRecord($ownerRecord, $pageClass)`: an override returning the owner check alone replaces the related model policy's `viewAny()` check and shows the tab to users that policy denies.
- Put the owner check first, so a tab hidden by the owner never consults the policy, and keep it in one shared static helper when several relation managers apply the same rule.
- Enforce the same check on the nested resource's Create, Edit, and View pages through one trait whose `mount{TraitName}()` throws a 404 for a denied owner, and in its importer, which fails every row of a denied owner.
- Test both sides: an owner the check hides, and an allowed owner whose tab shows to a user holding the related model's `ViewAny` permission and stays hidden from a user without it.

```php
public static function canViewForRecord(Model $ownerRecord, string $pageClass): bool
{
    return $ownerRecord->status === Status::Published
        && parent::canViewForRecord($ownerRecord, $pageClass);
}
```

### Keep Filament classes declarative

> Extends: [Code quality tips](#code-quality-tips)

Resources, pages, relation managers, and `Schemas/` and `Tables/` classes describe what the UI is. Logic that computes, persists, guards, or recovers lives outside them.

- Extract a closure or page override (`handleRecordCreation()`, `mutateFormDataBeforeSave()`, `beforeSave()`, …) when it is **too long** — more than one expression, or any `try`/`catch`, loop, query, or branching beyond one ternary or `??` — or **redundant** — the same logic in two or more places, however short.
- Leave single-expression configuration closures inline (`->visible(fn (Get $get): bool => $get('type') === 'draft')`), and never extract trivial single-caller code.

| Logic is… | Put it in | Shape |
| --- | --- | --- |
| Stateless, one resource | `{Plural}/Helpers/{Purpose}Helper.php` | `public static` typed methods |
| Stateless, used by two or more resources, importers, exporters, or non-resource pages | `app/Filament/Helpers/{Purpose}Helper.php` | `public static` typed methods; a mechanism stays generic (parameterised by model class, callbacks, or message maps), while a helper about one model's reference data may name that model (`{Model}ReferenceHelper`) |
| Needs the host (`$this`, page properties, lifecycle hooks, `$this->halt()`) | `{Plural}/Concerns/{Behavior}.php`, or `app/Filament/Concerns/` when several resources use it | A trait the page only `use`s |

- Follow the official `{hook}{TraitName}()` naming for every lifecycle hook a trait defines, Livewire's `mount{TraitName}()` and importer hooks included (`mountHasAuthorTabs()`, `beforeValidateImportsPostRecords()`).
- Keep the call site a one-liner that only forwards Filament's injected parameters:

```php
CreateAction::make()
    ->using(fn (array $data, string $model): Model => UniqueConstraintViolationHelper::create(
        $model, $data, ValidationHelper::abortOnUniqueConstraintViolation(...),
    ));
```

- Put the mechanism in the shared helper and only resource specifics (constraint names, messages, relation lists) in the per-resource helper that delegates to it; move a mechanism to `app/Filament/Helpers/` the moment a second resource needs it, never copy it.
- Name helpers by purpose (`ReferenceHelper`, `ValidationHelper`, `{Topic}OptionsHelper`, `{Topic}FilterHelper`), never by host (`ManagePostsHelper`).
- Keep extracted logic covered by the resource's tests; give a shared helper its own test file mirroring `app/Filament/Helpers/`.

### Keep each resource's validation in its ValidationHelper

> Extends:
>
> - [Code quality tips](#code-quality-tips)
> - [Validation](forms.md#validation)

- Scope a value that is unique only within other columns through `{Plural}/Helpers/ValidationHelper::compositeUniqueRule()`, called from the field's `->unique(modifyRuleUsing: ...)`, with `$record` typed as the resource's model and only the scope columns varying.
- Read a scope column the operator chooses in the same form (a type, a scale) with `callable $get`: that field's own rules validate the value.
- Read a nested resource's parent key on the server, never from the form state the browser sends back: take `?Post $record` and `mixed $livewire` and resolve the key through the parent-key component (`forms.md` → "Fill a nested resource's parent key on the server"), throwing when it resolves to nothing, so a forged key cannot point the check at another parent's rows:

```php
public static function compositeUniqueRule(Unique $rule, ?Post $record, mixed $livewire): Unique
{
    $categoryId = CategoryIdHidden::resolve($record, $livewire)
        ?? throw new LogicException('The post form has no category to check the title against.');

    return $rule->where('category_id', $categoryId)->ignore($record);
}
```

- Keep `->unique()`, not `->scopedUnique()`, on a soft-deleting model whose database unique index also covers trashed rows: `->scopedUnique()` skips trashed rows, so a duplicate of a trashed record would pass validation and hit the index.
- Map a unique-constraint violation that slips past validation (a race) to the field's message in `ValidationHelper::abortOnUniqueConstraintViolation()`, and route every create and save of a table with a unique constraint through the shared `UniqueConstraintViolationHelper`.
