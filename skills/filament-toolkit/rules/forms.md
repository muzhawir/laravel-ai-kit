---
name: forms
description: "Rules for form fields, custom fields, and validation."
paths:
    - "app/Filament/Resources/**/Schemas/*Form.php"
    - "app/Filament/Resources/*/*Resource.php"
    - "app/Filament/Components/*.php"
references:
    - https://filamentphp.com/docs/5.x/forms/overview.md
    - https://filamentphp.com/docs/5.x/forms/text-input.md
    - https://filamentphp.com/docs/5.x/forms/select.md
    - https://filamentphp.com/docs/5.x/forms/checkbox.md
    - https://filamentphp.com/docs/5.x/forms/toggle.md
    - https://filamentphp.com/docs/5.x/forms/checkbox-list.md
    - https://filamentphp.com/docs/5.x/forms/radio.md
    - https://filamentphp.com/docs/5.x/forms/date-time-picker.md
    - https://filamentphp.com/docs/5.x/forms/file-upload.md
    - https://filamentphp.com/docs/5.x/forms/rich-editor.md
    - https://filamentphp.com/docs/5.x/forms/markdown-editor.md
    - https://filamentphp.com/docs/5.x/forms/repeater.md
    - https://filamentphp.com/docs/5.x/forms/builder.md
    - https://filamentphp.com/docs/5.x/forms/tags-input.md
    - https://filamentphp.com/docs/5.x/forms/textarea.md
    - https://filamentphp.com/docs/5.x/forms/key-value.md
    - https://filamentphp.com/docs/5.x/forms/color-picker.md
    - https://filamentphp.com/docs/5.x/forms/toggle-buttons.md
    - https://filamentphp.com/docs/5.x/forms/slider.md
    - https://filamentphp.com/docs/5.x/forms/code-editor.md
    - https://filamentphp.com/docs/5.x/forms/hidden.md
    - https://filamentphp.com/docs/5.x/forms/custom-fields.md
    - https://filamentphp.com/docs/5.x/forms/validation.md
---

# Forms

## Overview

> References: https://filamentphp.com/docs/5.x/forms/overview.md

- Import `Filament\Forms\Components\TextInput`, `Filament\Schemas\Components\Icon`, `Filament\Schemas\Components\Utilities\Get`, `Filament\Support\Icons\Heroicon`.
- Merge the form data over the stored array before saving, at each level of nesting your fields edit so the form's values take precedence, when fields use dot notation to edit keys of an array (such as a JSON column cast to an array): the saved form data contains only the keys of fields that are saved, so updating the model replaces the stored array and removes the keys of fields that are not saved (such as disabled or hidden fields) and keys with no field. Do it, for example, in `mutateFormDataBeforeSave()` on an Edit page or `mutateDataUsing()` on an Edit action; when no field under the array is saved, the array is left out of the form data and its stored value is kept.
- Never set a label to an empty string to hide it, since that does not communicate the field's purpose to screen readers; call `->hiddenLabel()` instead, which hides it visually but keeps it accessible.
- Expect `->belowContent()` called after `->helperText()` to replace the helper text and remove its automatic association, because `->helperText()` uses the `belowContent()` slot; calling `->helperText()` again replaces that slot with helper text.
- Set a unique `->key()` or `->id()` on a `Filament\Schemas\Components\FusedGroup` that uses `->helperText()`, so its helper text is associated with the group; a fused group does not display its child fields' helper text.
- Expect `->default()` to be used only when a schema is loaded with no data: in a standard panel resource, defaults apply on the Create page, not the Edit page.
- Never treat `->disabled()` or `->readOnly()` as access control: disabling prevents editing through the field's built-in controls but does not prevent inspecting or copying its value, and neither replaces server-side authorization.
- Hide or disable a custom action (prefix, suffix, or extra item action) that changes a value when the field is not editable, because custom actions keep their own visibility and disabled settings.
- Expect a `->disabled()` field not to be saved; call `->saved()` to save it while keeping it not editable.
- Expect a skilled user to still edit the value of a field that is both `->disabled()` and `->saved()`, by manipulating Livewire's JavaScript.
- Expect `->saved()` not to override a disabled top-level schema: calling `getState()` on that schema still validates it, but returns an empty array.
- Read the value from the record instead of the form's state when other logic in the form (such as another field's validation rules or a relationship's `condition`) depends on a disabled or hidden field: even when such a field is not saved, a skilled user can still change its value in the form's state.
- Match operation names exactly: operation-name checks compare the exact full string, not an action class or a name suffix, and in an action modal schema an `edit` action opened under `manage` has the operation `manage.edit` (deeper mounted chains include all parent names, such as `manage.users.edit`); pass every exact value to match, such as `->disabledOn(['edit', 'manage.edit'])`. The array lists alternatives to match; the schema still has only one operation string.
- Expect `->disabledOn()` to overwrite any previous call to `->disabled()`, and vice versa.
- Expect a field with both `->hidden()` and `->visible()` to be shown only when both indicate that it is visible.
- Never add user input directly into the JavaScript string passed to `->hiddenJs()`, as it is executed in the browser and leads to XSS; use user input from `$state` or `$get()` only as a string value, never evaluated as JavaScript code.
- Never add user input directly into the JavaScript string passed to `->visibleJs()`, as it is executed in the browser and leads to XSS; use user input from `$state` or `$get()` only as a string value, never evaluated as JavaScript code.
- Expect a field with both `->hiddenJs()` and `->visibleJs()` to be shown only when both indicate that it is visible.
- Expect `->hiddenOn()` to overwrite any previous call to `->hidden()`, and vice versa.
- Expect `->hiddenOn()` and `->visibleOn()` to match exact operation names, including the full mounted action chain in action modals: `->hiddenOn('edit')` does not match `manage.edit`, so use `->hiddenOn(['edit', 'manage.edit'])` to match either value; passing an array does not give the schema multiple operations.
- Expect `->visibleOn()` to overwrite any previous call to `->visible()`, and vice versa.
- Expect a `->placeholder()` to be displayed in the UI only and never saved when the form is submitted.
- Expect actions using `->actionJs()` not to be able to open modals.
- Expect repeated calls to `->extraAttributes()`, `->extraInputAttributes()`, or `->extraFieldWrapperAttributes()` to overwrite the previous attributes by default; pass `merge: true` to merge them instead; when merging, each callback registration is evaluated separately, even if the same callback is registered more than once.
- Expect hints and text in a field's extra content slots not to be associated with the input automatically; only `->helperText()` is. To associate other instructions, give the text an ID with `->extraAttributes()` and reference it from the input with `->extraInputAttributes()`.
- Expect an explicit `aria-describedby` to replace the generated references, including helper text and errors; to keep them, pass `->extraInputAttributes()` a closure that adds `$component->getDescriptionIds()` to your IDs.
- Keep instruction IDs unique, including in repeaters, and update the reference when conditional instructions should no longer describe the field: hiding the text alone can leave it available to screen readers.
- Expect attributes you provide to override Filament's accessibility defaults, and an explicit `null` to remove an attribute. Use `->extraInputAttributes()` for native inputs, rich editors, and file uploads; `->extraAttributes()` for toggles; `->extraTriggerAttributes()` for custom date and time pickers; and `->extraAttributes()` or `->extraAlpineAttributes()` for other editors and sliders where supported; for a modal table select, configure the opening action's `->extraAttributes()` using `->selectAction()`.
- Keep a label for each field, using `->hiddenLabel()` when it should be visually hidden; use `->required()` for validation, since `->markAsRequired()` only controls the marker and does not add validation. Expect the marker to include screen-reader text by default, which built-in fields omit when they already expose their required state separately.
- Preserve the label, helper text, and error IDs in your custom markup when replacing a field wrapper.
- Never render multiple fields with the same state path in the same form at the same time, as it is not supported; give fields with the same name in separate repeater items or nested groups distinct full state paths, and keep explicit IDs unique on the page.
- Name injected utility parameters exactly as documented (`$state`, `$rawState`, `$get`, `$set`, `$record`, `$operation`, …); otherwise Filament does not know what to inject.
- Expect the schema not to refresh when a non-reactive field's value changes, only on the next interaction that makes a request to the server; make the field `->live()` when something must react to its changes.
- Expect the typed `Get` methods (`$get->string()`, `$get->integer()`, …) to assume the state cannot be `null`; pass `isNullable: true` to force a nullable return type.
- Compare the injected `$operation` with the exact full string: in an action modal schema it is the full mounted action name chain, such as `edit` or `manage.edit`, so never compare only its suffix or the action's class.
- Never concatenate user input into the string passed to `Filament\Schemas\JsContent`, as it is evaluated in the browser and leads to XSS; values read at runtime via `$state` or `$get()` are safe only as string values inside the expression, never evaluated as JavaScript code.
- Expect a schema not to re-render when a field is used, by default; `->live()` re-renders it on every interaction, regenerating the whole Livewire component's HTML through a network request, while `->live(onBlur: true)` waits until the field loses focus and `->live(debounce: 500)` waits until the user stops typing for that many milliseconds.
- Expect `$set()` not to call the `->afterStateUpdated()` hook of the field it sets, by default; pass `shouldCallUpdatedHooks: true` to call it.
- Expect a field with `->saved(false)` to be absent from the array returned by `getState()`, with any relationships associated with it not saved either; it is still validated.
- Expect each method to affect a component as follows: `->disabled()` and `->saved(false)` leave its state out of `getState()` and skip its relationships, but still validate it; `->disabled()->saved()` returns its state and saves its relationships; `->disabled()->saveRelationshipsWhenDisabled()` saves its relationships without returning its state; `->hidden()` returns no state, saves no relationships, and skips validation; `->hidden()->saveRelationshipsWhenHidden()` saves its relationships without returning its state or validating it with the rest of the form.
- Expect these methods on a layout component, such as a section, to apply to every component inside it: when the layout component is excluded (with `->disabled()`, `->hidden()`, or `->saved(false)`, or because its `schema()` is a disabled or hidden `Schema` object), the components inside it are excluded too and cannot opt back in with their own methods, so call `->saveRelationshipsWhenDisabled()` on the layout component to save the relationships inside a disabled `Schema` object; when it opts in (such as with `->disabled()->saved()`), the components inside it are included the same way, and a component inside it that is itself disabled, hidden, or not saved needs its own opt-in.
- Never add user input directly into the JavaScript string passed to `->afterStateUpdatedJs()`, as it is executed in the browser and leads to XSS; use user input from `$state` or `$get()` only as a string value, never evaluated as JavaScript code.
- Initialize the newly displayed fields when a layout component's `schema()` closure returns different fields based on another field's value, for example by finding the component by its `->key()` in the other field's `->afterStateUpdated()` and calling `fill()` on its child schema.
- On a password field of a schema that changes an existing password, pass `->saved(fn (?string $state): bool => filled($state))` so an empty field does not overwrite the existing password; hashing in `->dehydrateStateUsing()` is not needed when the model casts `'password' => 'hashed'`.
- Expect a layout component with `->relationship()` to load and save a `HasOne`, `BelongsTo`, or `MorphOne` relationship, and to create the related record automatically when it does not exist.
- Make the foreign key column `nullable()` when saving to a `BelongsTo` or `MorphTo` relationship, because Filament saves the schema first and the relationship immediately after, filling in the foreign ID and saving again.
- Keep an observer on the schema's model from depending on the relationship existing when the record is created; move such logic to a hook that runs after the relationship is attached, like `updated()`.
- Pass the `relatedModel` parameter of `->relationship()` for a `MorphTo` relationship when Filament must create records; without it, Filament only updates existing records.
- Expect a `condition` function passed to `->relationship()` that returns `false` to skip creating the related record, or to delete it when it already exists.
- Expect a layout component using `->relationship()` that is hidden when the form is submitted to be skipped entirely by default (no record created or updated, any existing record left untouched); call `->saveRelationshipsWhenHidden()` only when the relationship must be saved while hidden, such as when its values come from defaults.
- Expect `->saveRelationshipsWhenHidden()` not to save a component that uses `->saved(false)`.
- Use `->saveRelationshipsWhenHidden()` for state your application sets, such as defaults: hidden components are not validated with the rest of the form, so a field that saves a relationship itself (such as a `Select` or `CheckboxList`) is not validated while it is hidden, and the fields inside a hidden `relationship()` layout component are validated only when its related record is saved, after the rest of the form, where the user cannot see any validation errors. A hidden component's state is still sent from the browser, so check the state before saving (for example in a lifecycle hook) when users must not be able to choose what is saved.
- Expect `->saveRelationshipsWhenHidden()` combined with a `condition` that returns `false` while the component is hidden to delete any existing related record when the form is submitted; to only skip saving while hidden, omit `->saveRelationshipsWhenHidden()` and rely on the default.

## Text input

> References: https://filamentphp.com/docs/5.x/forms/text-input.md

- Import `Filament\Forms\Components\TextInput`, `Filament\Support\Icons\Heroicon`.
- Expect some input type methods, such as `->email()`, to also provide validation.
- Never rely on `->datalist()` to restrict values: its options are only recommendations and the user can still type any value; use a select field to strictly limit users to predefined options.
- Expect `->copyable()` to work only when SSL is enabled for the app.
- Expect Alpine.js to send the entire masked value of a `->mask()` field to the server; call `->stripCharacters()` with the characters to remove when they must be stripped before validating and saving.
- Expect `->trim()` to apply to PHP state reads (including `$get()`), validation, and submitted input without changing the browser value, and to run before custom casts and dehydration callbacks, not on their output; read `$rawState` for the untrimmed input.
- Expect a `->readOnly()` field to still be sent to the server on submit, where it can be mutated with the browser console or JavaScript; call `->saved(false)` to prevent this.
- Expect `->minLength()`, `->maxLength()`, and `->length()` to add both frontend and backend validation.
- Expect a `->tel()` field to be validated with the regex `/^[+]*[(]{0,1}[0-9]{1,4}[)]{0,1}[-\s\.\/0-9]*$/`; call `->telRegex()` to change it.

## Select

> References: https://filamentphp.com/docs/5.x/forms/select.md

- Import `Filament\Forms\Components\Select`, `Filament\Forms\Components\ModalTableSelect`, `Filament\Forms\Components\MorphToSelect`, `Filament\Forms\Components\MorphToSelect\Type`.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize; only the JavaScript select (`->native(false)`) displays it.
- Define both `->getSearchResultsUsing()` and `->getOptionLabelUsing()` when providing custom search results instead of `->options()`: filter the results with the injected `$search`, and return `null` from `->getOptionLabelUsing()` for an invalid option, since Filament uses it to label the selected option and to validate that the selected value is in the list of options.
- Expect a searchable select to wait 1000 milliseconds before searching and between searches by default; never lower `->searchDebounce()` too much, as the high number of network requests makes the select slow and unresponsive.
- Add an `array` cast to the model property when saving a `->multiple()` select with Eloquent, since its options are returned in JSON format.
- Define `->getOptionLabelsUsing()` instead of `->getOptionLabelUsing()` on a `->multiple()` select with custom search results: it receives `$values`, returns a `$key => $value` array, and validates the selected options, so leave every invalid option out of the returned array.
- Expect a `->relationship()` select, like a `ModalTableSelect` with a `BelongsTo` relationship, to set the selected foreign key on the record itself when the form's relationships are saved, so removing the key from the form's data (in `mutateFormDataBeforeSave()`, `mutateFormDataBeforeCreate()`, or an action's `mutateDataUsing()`) does not stop it from being saved; to prevent a user from changing the key, use `->disabled()` or `->saved(false)` on the select. Setting the key to the value you want in the data instead works only when the foreign key is fillable (otherwise the value you set is discarded and the selected key is saved), and on create an empty key is still filled from the select, so set a value that is not `null`.
- Expect `->multiple()` with `->relationship()` to use a `BelongsToMany` relationship, saving to its pivot table on submit, with the field name as the relationship name when no `name` is given.
- Call `->disabled()` before `->relationship()` when using it with `->multiple()`, so the `->saved()` call from `->disabled()` is not applied after the `->relationship()` configuration.
- Expect a searchable relationship select to search only the relationship's title column by default; pass an array of columns to `->searchable()` to search across several.
- Group any `orWhere()` conditions inside a `where()` callback when customizing a relationship query (the `modifyQueryUsing` argument of `->relationship()`, including a `ModalTableSelect`'s, and `->modifyOptionsQueryUsing()` of a `MorphToSelect`), so the query's other conditions still apply; when returning a new query, keep the relationship's existing constraints, and when selecting specific columns, include the related key. The default lookup rejects an option whose key does not match the selected value, but does not fix the query itself.
- Never assume that creating an option with `->createOptionForm()` checks the related model's `create()` policy, even in a resource form; authorize the option action separately from the parent resource.
- Return the primary key of the newly created record from `->createOptionUsing()`.
- Never assume that editing an option with `->editOptionForm()` checks the selected record's `view()` or `update()` policy; authorize the option action before its modal is filled, not only when saving changes.
- Expect the edit option form to be filled with the related record's non-hidden attributes by default, including attributes without a field in `->editOptionForm()`; limit the data sent to the browser with `->fillEditOptionActionFormUsing()`, which does not replace action authorization or record scoping.
- Authorize option creation and editing yourself, separately from access to the form's parent record, through `->authorize()` on the actions configured with `->createOptionAction()` and `->editOptionAction()`; outside a panel, use your application's authentication guard instead of `Filament::auth()`.
- Authorize editing against `$component->getSelectedRecord()`, not the action's injected `$record`, which may be the parent form record; include a separate `view()` policy check in the authorization callback when your application requires one.
- Authorize the operation your callback performs when customizing persistence with `->createOptionUsing()` or `->updateOptionUsing()`.
- Treat the selected ID as client-controlled form state: apply tenant or ownership restrictions with the `modifyQueryUsing` argument of `->relationship()` when resolving the record for editing, because a parent resource's query restrictions do not scope the related model and allowing a record to be selected does not authorize editing it.
- Expect relationship queries to retain the related model's global scopes, and Filament to query the selected relationship again, applying its current global scopes, when validating the field or when a mounted action belonging to the field resolves the selected record (the edit option action and custom prefix or suffix actions included); other label lookups may reuse an already-loaded relationship for display.
- Pass `->types()` to a `MorphToSelect`.
- Re-query and authorize a model stored in a public Livewire property (such as `$team`) before using it to scope options in `->modifyOptionsQueryUsing()`, including any tenant or ownership restrictions, because Filament does not re-query or authorize it on later requests.
- Expect a `MorphToSelect` to save its type and key together: when the type select is not saved (for example because it is `->disabled()` or `->hidden()`), the key select uses the type stored on the record instead of the one in the form's state, or the type select's `->default()` when there is no record yet, ignoring a type that is only filled into the form's state (in a custom form, pass the record instance to `model()` for this to work); when the key select is not saved (for example because it is `->disabled()`), the type cannot be changed from the one stored on the record; and a key select hidden with `->modifyKeySelectUsing()` is not saved, except that clearing the type also clears the key.
- Expect Filament to escape HTML in option labels by default; when calling `->allowHtml()`, ensure the HTML is safe to render, otherwise the application is vulnerable to XSS attacks.
- Expect a searchable select or multi-select to display 50 options by default; never raise `->optionsLimit()` too high, as high in-browser memory usage makes the select slow and unresponsive.
- Give a `ModalTableSelect` a table configuration class whose `configure()` method accepts the `Table` object and returns it, and pass the class name to `->tableConfiguration()`.
- Keep a `ModalTableSelect`'s relationship on the related model's primary key, which is the default, because the table identifies records by their primary key: a `BelongsTo` relationship with a custom owner key or a `BelongsToMany` relationship with a custom related key is not supported.
- Never rely on filtering a `ModalTableSelect` table's query with `->modifyQueryUsing()` or `->tableArguments()` to restrict selection: it is presentational, and a user who tampers with the form state can still select and save an excluded record; scope the field's relationship query with the `modifyQueryUsing` argument of `->relationship()` instead, which Filament validates submitted values against.
- Expect Filament to apply the `->in()` rule to every select by default, deciding validity by the presence of a valid option label and rejecting disabled options; with `->relationship()`, `->getOptionLabelUsing()` and `->getOptionLabelsUsing()` are defined automatically.
- Write automated tests for your forms to ensure selected option validation works as expected; the docs strongly suggest it because this validation is crucial.
- Return a label from `->getOptionLabelUsing()` only when the key of the record you find is the selected value, if you disable options: a database lookup such as `Author::find($value)` can also find a record for a value that is not exactly its key (such as `'02'` for the key `2`), which Filament then accepts and a `->disableOptionWhen()` check for `'2'` does not match.

## Checkbox

> References: https://filamentphp.com/docs/5.x/forms/checkbox.md

- Import `Filament\Forms\Components\Checkbox`.
- Add a `boolean` cast to the model property when saving a checkbox's value with Eloquent.

## Toggle

> References: https://filamentphp.com/docs/5.x/forms/toggle.md

- Import `Filament\Forms\Components\Toggle`.
- Add a `boolean` cast to the model property when saving a toggle's value with Eloquent.

## Checkbox list

> References: https://filamentphp.com/docs/5.x/forms/checkbox-list.md

- Import `Filament\Forms\Components\CheckboxList`.
- Add an `array` cast to the model property when saving a checkbox list with Eloquent, since its options are returned in JSON format.
- Use the same key in the `->descriptions()` array as in the options array, so each description matches the right option.
- Expect Filament to escape HTML in option labels by default; when calling `->allowHtml()`, ensure the HTML is safe to render, otherwise the application is vulnerable to XSS attacks.
- Set up the form's model before using `->relationship()` in a form inside your own Livewire component; otherwise Filament does not know which model to retrieve the relationship from.
- Expect `->relationship()` to point to a `BelongsToMany` relationship, loading the options from it and saving them back to its pivot table on submit.
- Call `->disabled()` before `->relationship()` when using both, so the `->saved()` call from `->disabled()` is not applied after the `->relationship()` configuration.
- Group any `orWhere()` conditions inside a `where()` callback in the `modifyQueryUsing` argument of `->relationship()`, so the query's other conditions still apply.

## Radio

> References: https://filamentphp.com/docs/5.x/forms/radio.md

- Import `Filament\Forms\Components\Radio`.
- Use the same key in the `->descriptions()` array as in the options array, so each description matches the right option.

## Date-time picker

> References: https://filamentphp.com/docs/5.x/forms/date-time-picker.md

- Import `Filament\Forms\Components\DateTimePicker`, `Filament\Forms\Components\DatePicker`, `Filament\Forms\Components\TimePicker`.
- Expect a field with `->timezone()` to still store dates in the app's configured timezone, loading them in the given timezone and converting them back when the form is saved.
- Expect a field without `->timezone()` to use Filament's default timezone, which `Filament\Support\Facades\FilamentTimezone::set()` sets in a service provider's `boot()` method and which other parts of Filament also use.
- Expect `DatePicker` and `DateTimePicker::make()->time(false)` to use the app's timezone, ignoring both `->timezone()` and Filament's default timezone: plain dates are interpreted in the app's timezone, and values with an offset or timezone (including Eloquent's serialized dates) are converted to it before the selected date is determined; use a `DateTimePicker` with a time input to preserve the time as well as the date.
- Expect a date-only field whose storage `->format()` contains an unescaped `U` token to determine the selected date with `->timezone()` or the app's timezone; Filament's default timezone still does not apply to it.
- Expect the JavaScript date picker (`->native(false)`) not to allow direct date entry; use the native date picker when users need to type dates.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize; only pickers using `->native(false)` display it.
- Never rely on `->datalist()` to restrict dates: it works only without the JavaScript date picker, its options are only recommendations, and the user can still type any value; use a select field to strictly limit users to predefined options.
- Expect a `->readonly()` field to still be sent to the server on submit, where it can be mutated with the browser console or JavaScript; call `->saved(false)` to prevent this. Read-only JavaScript date pickers remain focusable but cannot open the picker or clear the value.
- Expect `->minDate()` and `->maxDate()` on date-only fields (`DatePicker` or `DateTimePicker::make()->time(false)`) to ignore the time portion of each limit, allowing the entire minimum and maximum calendar dates without converting the limits to another timezone.
- Expect `->minDate()` and `->maxDate()` on time-only fields (`TimePicker` or `DateTimePicker::make()->date(false)`) to ignore the date portion of each limit; keep the minimum time no later than the maximum time, as these limits do not support ranges that cross midnight.
- Expect `->seconds(false)` to ignore seconds when checking both the selected value and its limits, without changing the storage `->format()` or removing seconds already preserved by it.
- Expect a `->minDate()` or `->maxDate()` function that returns `null` not to apply the validation rule.

## File upload

> References: https://filamentphp.com/docs/5.x/forms/file-upload.md

- Import `Filament\Forms\Components\FileUpload`.
- Restrict accepted file types with `->acceptedFileTypes()` or `->image()`, and configure the web server so uploaded files cannot execute as code.
- Expect a `FileUpload` to accept any string path within the configured disk by default, because its value is a client-controlled string a tampered request can change to any other file on the same disk; when the disk holds files for more than one user, tenant, or record, call `->preventFilePathTampering()` on the field or use a dedicated disk containing only files the current user may access. `->directory()` only changes where new uploads are stored and does not restrict which existing paths can be submitted.
- Expect files to be uploaded to the storage disk defined in the configuration file by default (changeable with the `FILESYSTEM_DISK` environment variable).
- Serve files from the same domain as the app, or with the appropriate CORS headers, so FilePond can preview them: keep `APP_URL` correct or set the correct URL in the filesystem driver, and set up CORS headers when hosting files on a separate domain like S3.
- Expect files to be uploaded with `private` visibility unless the disk is set to `public`: the default depends on the disk's name, not its filesystem configuration, so call `->visibility()` explicitly when a custom disk's name does not reflect its intended visibility.
- Delete files from the disk yourself when they are removed, as Filament is unaware whether they are depended on elsewhere (for example, by observing a model event).
- Add an `array` cast to the model property when saving `->multiple()` file URLs with Eloquent, since they are stored in JSON.
- Expect newly uploaded files to get a random name by default, generated by Laravel's `hashName()` with an extension based on the detected MIME type, so they never conflict with existing files; `->preserveFilenames()` uses the client-supplied name instead.
- Consider the risk of storing user-controlled file names before using `->preserveFilenames()` or `->getUploadedFileNameForStorageUsing()`: `->acceptedFileTypes()` validates the detected MIME type with Laravel's `mimetypes` rule, and Laravel's block of common PHP file extensions is not a general allowlist of safe extensions or a substitute for secure web server configuration.
- Configure the web server so it cannot execute uploaded files as code when serving them from a `local` or `public` disk, since executable uploads can otherwise lead to remote code execution; S3 avoids this attack vector but does not replace file validation or access controls.
- Use `->storeFileNamesIn()` to display original file names without using them as storage paths, keeping the random names on disk; add an `array` cast to that model property too when uploading `->multiple()` files.
- Make `->preserveFilenames()` and `->getUploadedFileNameForStorageUsing()` accessible only to trusted users in all cases: user-chosen names can conflict with existing files, and users can overwrite each other's content unless scoped to a specific directory.
- Return from `->getUploadedFileNameForStorageUsing()` a file name relative to the field's `->directory()` (or the disk root when none is configured): nested paths such as `invoices/receipt.pdf` are supported, and absolute paths and paths that resolve outside that directory throw an `InvalidArgumentException`; this check applies to new uploads, including preserved file names, not to previously stored path values.
- Call `->preventFilePathTampering()` on a field whose files must not be accessible to other users, when none of your fields rely on setting its path from elsewhere (such as a pre-uploaded template or a "copy from another record" button); Filament accepts any submitted path by default, so an attacker could otherwise make the record reference, and serve a signed URL for, someone else's file.
- Expect `->preventFilePathTampering()` to compare every submitted string path with the value loaded from the record (`$record->getOriginal()` for the attribute matching the field name) and fail validation on a mismatch or on a value that is neither a string nor a new upload, letting new uploads through, allowing the field to be cleared, and checking each entry of a `->multiple()` field; the same check runs before the field returns existing file metadata or preview, open, and download URLs, including when it is disabled.
- Expect `->preventFilePathTampering()` without a record on the form (such as on a create page) to fail validation for every submitted string path unless the `allowFilePathUsing` callback approves it; new uploads are unaffected.
- Never treat disabling the field or `->visibility('private')` as path authorization: existing files still load for display, and on disks that support temporary URLs a tampered path can make a file readable before submit; path authorization only restricts access through the field, so still authorize your own file-serving routes and never store private files where they are publicly accessible.
- Approve only exact trusted paths in the `allowFilePathUsing` callback, which receives the path exactly as the client submitted it; never authorize an arbitrary directory with a prefix check, since the filesystem may normalize segments such as `..` after the callback runs.
- Expect `->avatar()` to allow only images to be uploaded.
- Expect opening the image editor on an existing image to remove and re-upload that image on save.
- Use `->automaticallyOpenImageEditorForAspectRatio()` only with a single aspect ratio and never with `->multiple()`, where it is not available.
- Set `->automaticallyResizeImagesMode()` (`force`, `cover`, or `contain`) for `->automaticallyResizeImagesToHeight()` and `->automaticallyResizeImagesToWidth()` to have an effect.
- Set the aspect ratio with `->imageAspectRatio()` before enabling `->automaticallyCropImagesToAspectRatio()`: the crop uses the same ratio as validation, and the optional argument of `->automaticallyCropImagesToAspectRatio()` controls whether cropping is enabled, not the ratio.
- Expect `->automaticallyCropImagesToAspectRatio()` to crop without user interaction, so the user cannot choose which part of the image to keep; use `->automaticallyOpenImageEditorForAspectRatio()` instead when users must control how their images are cropped.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize.
- Call `->appendFiles()` with `->reorderable()`, because FilePond may otherwise add newly uploaded files to the beginning of the list instead of the end.
- Return the URL from `->getOpenableFileUrlUsing()` and `->getDownloadableFileUrlUsing()`, which receive the stored `$file` path; returning `null` falls back to the default URL used to display the file.
- Expect files to be uploaded to Livewire's temporary storage directory and copied to the destination on submit by default; use `->moveFiles()` only when temporary uploads are stored on the same disk as permanent files.
- Expect `->storeFiles(false)` to return a temporary file upload object on submit instead of a permanently stored file path.
- Expect new uploads to be stored when the form is submitted, even when the field uses `->saved(false)` or `->dehydrated(false)`, with their stored paths written back to the field's raw state; use `->storeFiles(false)` when they must not be stored.
- Expect images, video, and audio files not to show the stored file name in the form's preview unless `->previewable(false)` is used, due to a limitation of the FilePond preview plugin.
- Compare the submitted state with the saved value before saving when the saved files must not change: `->deletable()` and `->reorderable()` only control the built-in remove and reorder interactions, the submitted file paths are saved in the submitted order (a path missing from the submitted state is removed from the saved value), and validation cannot detect these changes, since file rules such as `->acceptedFileTypes()` and `->maxSize()` only run against newly uploaded files and `->minFiles()` and `->maxFiles()` only check the number of files. The Spatie Media Library plugin works differently: with `->deletable(false)` it keeps existing media missing from the submitted state, and it saves the submitted order only when `->reorderable()` is enabled.
- Expect the form to detect each file's existence, size, and type on the backend while loading, which can be time-consuming with remote storage and many files; call `->fetchFileInformation(false)` to disable it.
- Expect Livewire's file upload validation rules in `config/livewire.php` to apply as well, including the 12MB file size maximum; for larger files (such as requests failing with 422), raise `post_max_size` and `upload_max_filesize` in `php.ini` and the `max` rule in the `rules` key of `temporary_file_upload`, which Livewire checks before uploading.
- Expect many file upload validation rules, including image dimension and aspect ratio rules, to apply only to newly uploaded files: existing files uploaded before the rules were added are not re-validated.
- Call `->acceptedFileTypes()` (or `->image()`) with an explicit list of MIME types on every `FileUpload` unless you have a specific reason not to: by default it accepts any file type, so on a `local` or `public` disk served by a PHP-executing web server a user can upload a `.php` file and have it executed (remote code execution); the `mimetypes` rule it adds also blocks PHP-family extensions (`.php`, `.phtml`, `.phar`, …).
- Pass `->minSize()` and `->maxSize()` in kilobytes.

## Rich editor

> References: https://filamentphp.com/docs/5.x/forms/rich-editor.md

- Import `Filament\Forms\Components\RichEditor`, `Filament\Forms\Components\RichEditor\RichContentRenderer`, `Filament\Forms\Components\RichEditor\RichContentCustomBlock`, `Filament\Forms\Components\RichEditor\MentionProvider`.
- Expect Livewire to limit nested property paths to 10 levels by default, which may not be enough for lists and tables; on a `Livewire\Exceptions\MaxNestingDepthExceededException`, publish Livewire's configuration only when `config/livewire.php` does not exist yet (the command overwrites it), then change only the `max_nesting_depth` value in its existing `payload` array.
- Expect the rich editor to store HTML by default; with `->json()` it stores TipTap JSON, so add an `array` cast to the model property when saving it with Eloquent.
- Keep JSON documents loaded into or submitted through the rich editor at a nesting depth of at most 100, counting every object and array, attributes and custom block configuration included: a deeper document is reset to an empty document before processing, whether the field is stored as JSON or HTML, and saving the field then replaces the original content.
- Make documents render with the registered PHP TipTap extensions: Filament runs their HTML serialization callbacks when hydrating and saving the field, even in JSON mode, and a serialization failure resets the whole field document to an empty document, which saving then stores in place of the original content; `RichContentRenderer` returns empty HTML for serialization failures in existing stored content without changing storage.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize; the rich editor displays it even when disabled.
- Use `RichContentRenderer` to output HTML when the content is stored as JSON or needs processing such as private image URLs: `->toHtml()` returns a string, and echoing the renderer object in Blade outputs the HTML without escaping.
- Pass the editor's changed file attachment disk or visibility to the renderer too (`->fileAttachmentsDisk()`, `->fileAttachmentsVisibility()`), so it generates the correct URLs.
- Sanitize rich editor HTML whenever you output it yourself: the editor sends raw HTML to the backend and attackers can replace it with any raw HTML string, so outputting it unsanitized exposes the site to XSS. Filament sanitizes it in components such as `TextColumn` and `TextEntry`, but in your own Blade view it is your responsibility, for example with `str($record->content)->sanitizeHtml()`.
- Expect `RichContentRenderer` to sanitize the editor's content but to treat HTML returned by registered custom blocks as trusted application HTML; escape or sanitize user-supplied configuration values yourself in both the block's output and its preview.
- Expect Filament's built-in HTML sanitizer to permit inline `style` attributes, so CSS properties like `background: url(...)` or `position: fixed` are not stripped; consider restricting the sanitizer's default configuration when content comes from untrusted users.
- Expect uploaded images to be stored publicly on the storage disk by default; change this with `->fileAttachmentsDisk()`, `->fileAttachmentsDirectory()`, and `->fileAttachmentsVisibility()`.
- Treat each image's `data-id` as client-controlled: a request can change it to any other identifier on the same disk, making the rendered content reference, and serve a signed URL for, someone else's file. Filament accepts this by default, so call `->preventFileAttachmentPathTampering()` on the field when none of your editors rely on inserting existing files (such as an image library or a "copy from another record" button).
- Expect `->preventFileAttachmentPathTampering()` to parse the record's original content (`$record->getOriginal()` for the attribute matching the field name) and fail validation for any other existing `data-id`, checking the content both as submitted and as it will be saved; newly uploaded images pass through while the editor is enabled, but a disabled editor that is still saved allows only the `data-id` values already present.
- Expect the default file attachment provider to perform no per-record scoping: any `data-id` resolving to a file on the configured disk is accepted unless `->preventFileAttachmentPathTampering()` is enabled or the disk holds only files the current user may access, and `->fileAttachmentsDirectory()` only changes where new attachments are stored. The `spatie/laravel-medialibrary` provider only generates URLs for the record's own media but does not reject the submitted content, so also use `->preventFileAttachmentPathTampering()` when unapproved IDs must fail validation.
- Expect `->preventFileAttachmentPathTampering()` without a record on the form (such as on a create page) to fail validation for every existing `data-id` unless the `allowFilePathUsing` callback approves it; new uploads are unaffected.
- Approve only exact trusted paths in the `allowFilePathUsing` callback, which receives the path exactly as the client submitted it; never authorize an arbitrary directory with a prefix check, since the filesystem may normalize segments such as `..` after the callback runs.
- Expect uploaded images to accept only `image/png`, `image/jpeg`, `image/gif`, and `image/webp` and at most 12288 KB by default; pass `->fileAttachmentsAcceptedFileTypes()` MIME types and `->fileAttachmentsMaxSize()` in kilobytes to change this.
- Extend `Filament\Forms\Components\RichEditor\RichContentCustomBlock` for each custom block, returning a unique identifier from `getId()` and the side panel label from `getLabel()`.
- Treat a custom block's `$config` as untrusted user input, including when it comes from saved content, because Filament does not sanitize the HTML returned by `toPreviewHtml()` or `toHtml()`: escape plain text with Blade's `{{ }}` or Laravel's `e()`, validate user-supplied URLs before rendering them, and sanitize a configuration value that intentionally contains HTML before including it in the preview or the final output.
- Escape or sanitize user-supplied configuration values inside each block's `toHtml()` method and never return user-supplied HTML directly from it, because the renderer preserves custom block HTML without sanitization.
- Make a custom HTML sanitizer escape HTML characters in text and attribute values, as Filament's built-in one does; a custom block is restored only when its complete placeholder (`<div data-id="…"></div>`) survives the sanitizer unchanged.
- Expect merge tag values to render as plain text unless they implement `Htmlable` (such as `HtmlString`), which renders their HTML without escaping.
- Expect items passed to a `MentionProvider`'s `->items()` to be sent to the browser along with the editor.
- Provide `->getLabelsUsing()` alongside `->getSearchResultsUsing()` on a `MentionProvider`, because only the mention's `id` is stored in the content.
- Ensure a mention `->url()` built from user input cannot resolve to a scheme like `javascript:` or `data:`, since it is rendered directly into an `href` attribute; wrapping it in `Str::sanitizeUrl()` allows only `http`, `https`, and relative URLs.
- Use the same configuration in the editor and the renderer when using private images, custom blocks, merge tags, mentions, or plugins; to register it once, use the `InteractsWithRichContent` trait and the `HasRichContent` interface on the model and register the attributes in `setUpRichContent()`.
- Specify the trigger character when passing a mention ID to the faker's `->mention()` while several mention providers are configured; `->customBlock()` without arguments only selects registered blocks implementing `CanGenerateFakeConfiguration`.
- Use `->action()` for Filament action modals in a custom `RichEditorTool`, so selection and focus return are preserved; when `->jsHandler()` opens your own dialog or another asynchronous interface, manage its focus and return it to a valid editor or toolbar control when it closes.
- Expect tools a plugin provides through `getEditorTools()` to be registered but not shown in the toolbar until added with `->toolbarButtons()` or `->enableToolbarButtons()`; plugin toolbar modifications are applied before user-level ones, so `->enableToolbarButtons()` and `->disableToolbarButtons()` always override them.
- Register a TipTap JavaScript extension with `FilamentAsset` in a service provider's `boot()` method using `->loadedOnRequest()`, so it is not downloaded until the rich editor is loaded on a page.
- Expect a custom JavaScript extension that imports from `@tiptap/core` or `@tiptap/pm/*` to include its own copy of these packages (around 150-200 KB per extension) and create another ProseMirror instance, which can fail to interoperate with the editor because ProseMirror relies on `instanceof` checks; Filament exposes its bundled TipTap and ProseMirror modules on `window.FilamentRichEditor.tiptap` to avoid this.
- Bundle your own copies of the TipTap modules when using them where the rich editor has not loaded yet, since `window.FilamentRichEditor.tiptap` is assigned only when the rich editor bundle loads; keep the locally installed `@tiptap/core` and `@tiptap/pm` versions roughly in sync with Filament's bundled version, or newer named exports may be `undefined` at runtime.

## Markdown editor

> References: https://filamentphp.com/docs/5.x/forms/markdown-editor.md

- Import `Filament\Forms\Components\MarkdownEditor`.
- Sanitize Markdown editor HTML whenever you output it yourself: the editor sends raw Markdown and HTML to the backend and attackers can replace it with any raw HTML string, so outputting it unsanitized exposes the site to XSS. Filament sanitizes it in components such as `TextColumn` and `TextEntry`, but in your own Blade view it is your responsibility, for example with `str($record->content)->markdown(['max_nesting_level' => 100])->sanitizeHtml()`.
- Expect Filament's Markdown nesting limit, which bounds deeply nested blocks before sanitization, to apply only when Filament renders disabled Markdown editors, Markdown text columns, text entries, and table summarizers, not when you call Laravel's Markdown helpers yourself, where the docs' sanitizing example passes it as `->markdown(['max_nesting_level' => 100])`.
- Expect Filament's built-in HTML sanitizer to permit inline `style` attributes, so CSS properties like `background: url(...)` or `position: fixed` are not stripped; consider restricting the sanitizer's default configuration when content comes from untrusted users.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize; disabled Markdown editors render static content and do not display it.
- Expect uploaded images to always be stored at a publicly available URL with public storage permissions, since temporary URLs are not supported in static content; `->fileAttachmentsDisk()` and `->fileAttachmentsDirectory()` only change where they are uploaded.
- Expect uploaded images to accept only `image/png`, `image/jpeg`, `image/gif`, and `image/webp` and at most 12288 KB by default; pass `->fileAttachmentsAcceptedFileTypes()` MIME types and `->fileAttachmentsMaxSize()` in kilobytes to change this.

## Repeater

> References: https://filamentphp.com/docs/5.x/forms/repeater.md

- Import `Filament\Forms\Components\Repeater`, `Filament\Forms\Components\TextInput`, `Filament\Forms\Components\Repeater\TableColumn`, `Filament\Forms\Components\Select`.
- Store repeater data in a `JSON` column, as the docs recommend, and give that column an `array` cast when using Eloquent.
- Expect `->defaultItems()` to be used only when a schema is loaded with no data: in a standard panel resource, default items appear on the Create page, not the Edit page.
- Never treat `->addable()` as server-side authorization or validation of the submitted state: it controls only the built-in add action. Without a relationship, the submitted items are saved as they are, so an item added to the submitted state is saved; with a relationship, defaults and items produced by an enabled clone action share the same relationship persistence path. Validate the submitted item count with `->maxItems()`, and reject relationship creation by returning `null` from `->mutateRelationshipDataBeforeCreateUsing()` or by enforcing authorization checks or policies in your application.
- Expect `->deletable()` to control only the built-in delete action: with a relationship, existing related records missing from the submitted state are kept instead of deleted; otherwise the submitted items are saved as they are, so an item missing from the submitted state is removed. Validate the state or check it before saving when the saved items must not change.
- Expect `->reorderable()` to control only the built-in reorder actions: with a relationship using `->orderColumn()`, existing records keep their saved order; otherwise the submitted items are saved in the submitted order.
- Call `->reorderable(false)` to prevent all reordering: `->reorderableWithDragAndDrop(false)` also removes the visually hidden fallback buttons, but explicitly enabled visible move buttons remain available.
- Expect `->relationship()` to configure a `HasMany` relationship, using the field name as the relationship name when none is passed.
- Keep related record primary keys to Unicode letters, combining marks, numbers, and the characters `_`, `-`, `@`, `+`, `=`, and `~` (integer IDs, UUIDs, and ULIDs are supported): keys containing other characters, such as spaces, commas, quotes, ampersands, or backslashes, are rejected rather than modified, to preserve record identity.
- Expect a disabled repeater not to delete or reorder items; when it still saves its relationship, with `->saved()` or `->saveRelationshipsWhenDisabled()`, it only creates and updates records for the items in its state, and never deletes related records or changes their order.
- Expect reordering relationship repeater items to be disabled by default, because the related model needs a column to store the order; enable it with `->orderColumn()`, passing that column's name.
- Never use a repeater directly on a `BelongsToMany` relationship to write pivot rows: the repeater saves its data to the related model, not the pivot table, so use a `HasMany` relationship to a pivot model instead.
- Give that pivot model a primary key column, like `id`, and set its `$incrementing` property to `true`, so Filament can track which repeater items were created, updated, and deleted.
- Return the modified data array from `->mutateRelationshipDataBeforeFillUsing()`; `->mutateRelationshipDataBeforeCreateUsing()` and `->mutateRelationshipDataBeforeSaveUsing()` return the modified array, or `null` to prevent the item from being created or saved.
- Expect the record passed to `->afterDelete()` to no longer exist in the database, although its attributes, such as its ID, are still accessible.
- Return the modified `Collection` from the `modifyRecordsUsing` argument of `->relationship()`, which filters the related records after they are retrieved from the database.
- Expect fields that were hidden or disabled when a relationship repeater's form was validated not to save relationships later (such as rich editor attachments): Filament remembers, per item key such as `record-1`, which fields may save relationships.
- Rename each submitted item key to its copy's key and pass the same renaming to `->moveRelationshipSavingToKeys()` when saving the form again to copies of the records (for example after copying a record and its related records), building the keys from the records you copied, never from data the user submitted; an item whose key is renamed without `->moveRelationshipSavingToKeys()` does not save its fields' relationships, and items containing another relationship repeater cannot be moved.
- Return a string from `->itemLabel()`, and make every field it reads from `$state` `->live()` when the label must update while the form is used.
- Expect a `->simple()` repeater to store a flat array of values instead of a nested array.
- Expect `$get()` and `$set()` inside a repeater's schema to be scoped to the current repeater item by default: use `../` to go up a level (`$get('../client_id')`), and expect `$get()`, `$get('')`, or `$get('./')` to return the current item's full data.
- Never treat `->minItems()` as authorizing individual relationship deletions: `->minItems()` and `->maxItems()` validate item counts only.
- Expect `->maxItems()` to be only a validation rule: Filament builds item schemas before evaluating it, and Livewire requests can render items without running form validation; limit item processing separately with `->maxItemsForProcessing()`.
- Expect `->distinct()` on a boolean field to allow only one item with `true`, and on fields like a select, radio, checkbox list, or toggle buttons to allow each option to be selected only once across all items.
- Expect `->fixIndistinctState()` and `->disableOptionsWhenSelectedInSiblingRepeaterItems()` to enable `->distinct()` and `->live()` on the field automatically.
- Pass `merge: true` to `->disableOptionWhen()` when adding another condition to disable options on a field using `->disableOptionsWhenSelectedInSiblingRepeaterItems()`.
- Expect `->maxItemsForProcessing()` to be disabled by default; once set, raw state above the limit makes Filament abort with an HTTP 413 response before building the item schemas, without truncating the data, and `null` disables it.
- Choose a `->maxItemsForProcessing()` limit that accommodates the existing records you need to edit, including records above your validation limit, because it also applies to data loaded from the database and a record above it cannot be opened through that form.
- Configure the processing limit separately on each component class (`Repeater`, `Builder`, and `Filament\Infolists\Components\RepeatableEntry`) when applying it globally with `configureUsing()` in a service provider's `boot()` method.
- Never treat `->maxItemsForProcessing()` as a security boundary or a guarantee of request duration: it applies to each repeater, builder, or repeatable entry separately (a parent's limit does not limit its nested components), builder limits count all raw items including unrecognized block types, and it does not bound request decoding or other work done by a request.
- Expect `->collapseAction()`, `->collapseAllAction()`, `->expandAction()`, and `->expandAllAction()` not to support confirmation modals; `->reorderAction()` supports `->requiresConfirmation()` and is invoked only when a drag changes the item order.
- Use the repeater's `->getItemState()` in extra item actions to get the item's validated data, which cancels the action and shows an error on the item when it is invalid; `->getItemStateSnapshot()` returns the state without validating it, still applying state transformations.

## Builder

> References: https://filamentphp.com/docs/5.x/forms/builder.md

- Import `Filament\Forms\Components\Builder`, `Filament\Forms\Components\Builder\Block`, `Filament\Forms\Components\TextInput`, `Filament\Actions\Action`.
- Store builder data in a `JSON` column, as the docs recommend, and give that column an `array` cast when using Eloquent.
- Give every `Builder\Block` a unique name and a component schema.
- Return the block label for the block picker from a block's `->label()` closure when `$state` is `null`, and the item label otherwise; make every field it reads from `$state` `->live()` when the label must update while the form is used.
- Give each block a `->preview()` view when using `->blockPreviews()`, which renders it instead of the block's form and passes the block data to the view as variables with the same names.
- Expect reordering to place the visible blocks first and retain the hidden blocks after them in the stored state when some blocks are hidden.
- Expect `->addable()`, `->deletable()`, and `->reorderable()` to control only the built-in actions, not the saved state: the builder saves the submitted blocks as they are, so blocks added, removed, or moved in the submitted state are saved that way; validate the state or check it before saving when the saved blocks must not change.
- Call `->reorderable(false)` to prevent all reordering: `->reorderableWithDragAndDrop(false)` also removes the visually hidden fallback buttons, but explicitly enabled visible move buttons remain available.
- Use group names in `->blocks()` that PHP keeps as string array keys, since integer keys (including numeric strings such as `'2026'`) are treated as ungrouped lists of blocks; groups affect only the picker, not the order or stored state of the blocks added.
- Never treat block visibility (`Block::visible()` and `Block::hidden()`) as authorization: it controls only the block picker and rendering, hidden blocks remain in the stored state, and it neither authorizes use of a block type nor guarantees validation or dehydration through a block schema unavailable to the current request. Builder state is client-writable, so enforce any restriction of block types by user, role, or operation in your own authorization and persistence logic before saving, and render stored block data safely.
- Expect each block to be usable an unlimited number of times by default; call `->maxItems()` on the block to limit it.
- Expect `$get()` and `$set()` inside a builder's schema to be scoped to the current item's `data` array by default: each `../` goes up one level (`$get('../../../client_id')` reaches the root of the form data), paths stay relative to the form's own state path when it has one, and `$get()`, `$get('')`, or `$get('./')` return the current block's `data` array, not the enclosing item with its `type` and `data` keys.
- Expect the builder's `->maxItems()` to be only a validation rule: Filament can build and render item schemas before validation rejects excessive item counts; limit item processing separately with `->maxItemsForProcessing()`.
- Expect `->maxItemsForProcessing()` to be disabled by default and independent of `->maxItems()`; once set, raw state above the limit (counting every raw item, including unrecognized block types) makes Filament abort with an HTTP 413 response before building the item schemas, without truncating the data. It limits the items of each builder, not the total nested items or fields in a request.
- Choose a `->maxItemsForProcessing()` limit that accommodates the existing records you need to edit, including records above your validation limit, because it also applies to data loaded from the database and a record above it cannot be opened through that form.
- Never treat `->maxItemsForProcessing()` as a security boundary or a guarantee of request duration; it is an opt-in performance safeguard.
- Expect `->addAction()`, `->addBetweenAction()`, `->collapseAction()`, `->collapseAllAction()`, `->expandAction()`, and `->expandAllAction()` not to support confirmation modals; `->reorderAction()` supports `->requiresConfirmation()` and is invoked only when a drag changes the block order.
- Use the builder's `->getItemState()` in extra item actions to get the item's validated data, which cancels the action and shows an error on the item when it is invalid; `->getItemStateSnapshot()` returns the state without validating it, still applying state transformations.

## Tags input

> References: https://filamentphp.com/docs/5.x/forms/tags-input.md

- Import `Filament\Forms\Components\TagsInput`.
- Expect tags to be stored in JSON by default, so add an `array` cast to the model property when saving them with Eloquent; `->separator()` stores them as a string separated by the given character instead.
- Expect `->trim()` to trim each tag in PHP state reads (including `$get()`), validation, and submitted input without changing the raw tag array, before custom casts and dehydration callbacks (not on their output) and, with `->separator()`, before joining; read `$rawState` for the untrimmed tags.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize.

## Textarea

> References: https://filamentphp.com/docs/5.x/forms/textarea.md

- Import `Filament\Forms\Components\Textarea`.
- Expect a `->readOnly()` textarea to still be sent to the server on submit, where it can be mutated with the browser console or JavaScript; call `->saved(false)` to prevent this.
- Expect `->trim()` to apply to PHP state reads (including `$get()`), validation, and submitted input without changing the browser value, and to run before custom casts and dehydration callbacks, not on their output; read `$rawState` for the untrimmed input.
- Expect the textarea's `->minLength()`, `->maxLength()`, and `->length()` to add both frontend and backend validation.

## Key-value

> References: https://filamentphp.com/docs/5.x/forms/key-value.md

- Import `Filament\Forms\Components\KeyValue`.
- Add an `array` cast to the model property when saving a key-value field's one-dimensional JSON object with Eloquent.
- Validate the state or check it before saving when the saved rows must not change: `->addable()`, `->deletable()`, `->editableKeys()`, `->editableValues()`, and `->reorderable()` control only the field's interface, not the saved state, and the submitted rows are saved as they are.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize.

## Color picker

> References: https://filamentphp.com/docs/5.x/forms/color-picker.md

- Import `Filament\Forms\Components\ColorPicker`.
- Expect the color picker to use HEX format by default; `->hsl()`, `->rgb()`, or `->rgba()` select another color format.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize.

## Toggle buttons

> References: https://filamentphp.com/docs/5.x/forms/toggle-buttons.md

- Import `Filament\Forms\Components\ToggleButtons`.
- Expect the field to store one selected option by default, with selecting it again clearing the field to `null`; with `->required()`, a single-select field can start empty but, once an option is selected, can only replace it, not clear it.
- Expect `->required()` on a `->multiple()` field to prevent submitting an empty value while still allowing every option to be deselected during editing.
- Add an `array` cast to the model property when saving a `->multiple()` field with Eloquent, since its options are returned in JSON format.

## Slider

> References: https://filamentphp.com/docs/5.x/forms/slider.md

- Import `Filament\Forms\Components\Slider`, `Filament\Forms\Components\Slider\Enums\PipsMode`, `Filament\Support\RawJs`.
- Expect a slider never to be empty (never `null` or an empty array): it has a default value out of the box, the minimum of its range, used when a form is empty, such as on a resource's Create page.
- Expect the slider's range to be 0 to 100 by default, with validation rules applied automatically so users cannot exceed it; `->range()` changes it, and the validation takes `->rangePadding()` into account.
- Expect any decimal value between the minimum and maximum to be selectable by default; `->step()` restricts values to a step size with automatic validation, and `->decimalPlaces()` rounds the selected values instead.
- Set a `->default()` array of values on a slider with multiple handles, to use when a form is empty, and add an `array` cast to the model property when saving multiple values with Eloquent.
- Pass `->fillTrack()` an array of `true` and `false` values with one more value than the number of handles when using multiple handles.
- Never rely on `->minDifference()` for validation: it does not impact the slider's validation, so a skilled user can manipulate the value with JavaScript to break the minimum difference, while still being prevented from leaving the range.
- Never rely on `->maxDifference()` for validation: it does not impact the slider's validation, so a skilled user can manipulate the value with JavaScript to break the maximum difference, while still being prevented from leaving the range.
- Include `Behavior::Tap` in the array passed to `->behavior()` when applying another behavior and you want to keep it, since it is a default behavior; `Behavior::Drag` (alone or with `Behavior::Fixed`) needs `->fillTrack([false, true, false])`, `Behavior::Fixed` does not validate the distance between handles on the backend, and `->minDifference()` and `->maxDifference()` do not work with `Behavior::Unconstrained`.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize.
- Never rely on the step values of a non-linear track (`->nonLinearPoints()`) for validation: they do not affect the slider's validation, so a skilled user can manipulate the value with JavaScript to select a value off a step, while still being prevented from leaving the range.

## Code editor

> References: https://filamentphp.com/docs/5.x/forms/code-editor.md

- Import `Filament\Forms\Components\CodeEditor`.
- Make a custom language module passed to `->language()` export a default function that returns a CodeMirror extension or array of extensions, built from the `language`, `state`, and `view` modules the function receives instead of separately bundled copies of CodeMirror, which can cause compatibility errors.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament hides it from assistive technologies, supplies an accessible loading status in the surrounding wrapper, and leaves the placeholder visible if the JavaScript fails to load or initialize.

## Hidden

> References: https://filamentphp.com/docs/5.x/forms/hidden.md

- Never use a `Filament\Forms\Components\Hidden` field to store sensitive or read-only information, because the user can still edit its value with the browser's developer tools.

## Custom fields

> References: https://filamentphp.com/docs/5.x/forms/custom-fields.md

- Import `Filament\Forms\Components\Field`, `Filament\Forms\Components\JsField`.
- Use a published module instead of the application's Vite manifest for a JavaScript field in a plugin.
- Expect form fields not to be Livewire components: public properties and methods defined on a field class are not accessible in its Blade view.
- Bind a custom field's view to its state with `$getStatePath()`, which resolves the correct property even inside a repeater or another component, and preserve the field's accessibility associations in its control markup.
- Compare `$operation` in a custom field's Blade view with the exact full string: in an action modal schema it is the full mounted action name chain, such as `edit` or `manage.edit`, so never compare only its suffix or the action's class.
- Let a custom configuration method accept a `Closure` in both its parameter and property types, and pass the value through `$this->evaluate()` in the getter so utility injection works.
- Expect a field's state binding to be deferred by default (sent on submit or the next Livewire request); apply the field's modifiers, such as `->live()`, in a custom view with `$applyStateBindingModifiers()` on the `wire:model` or `$wire.$entangle()` binding.
- Expect your application to own a JavaScript field's renderer and its dependencies, since Filament does not bundle a framework.
- Pass only trusted application URLs or `RawJs` code to `->renderer()`; never let user input choose executable modules or interpolate it into renderer expressions. Renderers are not sandboxed and must comply with the application's CSP and cross-origin policy, so validate and authorize submitted values in PHP, including for disabled or read-only fields.
- Call `props.onChange()` with the complete, JSON-serializable value (`null`, scalars, arrays, or objects) after a user interaction, never by mutating the incoming object, and never call it when receiving props or rendering, as this can create feedback loops; initialize a particular shape with `->default()`, and handle cleared values in your component.
- Expect renderer edits to update local Livewire state and be sent on the next request by default; `->live()` sends them immediately, `->live(onBlur: true)` waits for `props.onBlur()`, and `->live(debounce: 500)` waits after the latest edit, while other Livewire requests may send pending state earlier.
- Put the supplied `id` on the primary input, label additional inputs separately, and append extra description IDs to `ariaDescribedBy` instead of replacing it.
- Pass only JSON-serializable data intended for the browser to `->rendererConfiguration()`, never secrets, and treat configuration as immutable; it cannot override the state binding, changes made to it in JavaScript do not write back to PHP, and requests that skip rendering the field do not update its PHP-derived configuration. For a reusable field, override `getRendererConfiguration(): array` (default `[]`) instead.
- Use `props.onChange()` for ordinary edits to the field rather than `utilities.$set()`, which is deferred unless `isLive` is `true` and does not apply the target field's read-only configuration or state binding modifiers.
- Keep `utilities` intact when passing it to a framework, since spreading or destructuring its getters captures their current values; treat returned state as read-only, and expect reads not to subscribe to sibling-field changes, so use PHP configuration for updates after a server render.
- Keep property access such as `utilities.$get()` in Svelte components, or alias destructured functions (`const { $get: getState, $set: setState } = utilities`), since local names beginning with `$` are reserved there.
- Prefer `props.onChange()` over direct writes through `utilities.$wire` for field edits, since direct writes bypass the field's state binding timing; handle request failures, and stop using utilities when the renderer is destroyed.
- Keep PHP validation even when typing a renderer with TypeScript, narrow unspecified types before use, and keep `import type` so the bundler does not try to load the declaration file; state and configuration are read-only only in TypeScript, not frozen at runtime.
- Expect a server change whose value differs from a pending edit to update the renderer and cancel the pending debounce, and removing the field to cancel pending commits and call `destroy()`; a renderer that finishes initializing after removal is destroyed immediately.
- Make your initial UI exist when your mount function returns: Filament awaits the mount function before revealing the renderer, but does not wait for effects, asynchronous descendants, data fetching, or Suspense to finish, and a rendered fallback counts as initial UI.
- Clean up subscriptions, event listeners, and framework roots in `destroy()`, including when the host is already detached, and stop DOM work synchronously even if cleanup returns a promise; keep persistent data in the field value, not only in component-local state.
- Pass `->loadingPlaceholder()` only a Blade view or an `Htmlable` containing trusted HTML, and keep that HTML decorative and noninteractive: Filament renders it outside the Livewire-ignored `host`, hides it from assistive technologies, supplies an accessible loading status, and leaves it visible if the Async Alpine download fails.
- Render only inside `host` and never change its parent or siblings; PHP records, operations, closures, Blade slots, and rendered Filament child schemas are not available inside it, so compute serializable data in `->rendererConfiguration()` and keep server-rendered actions, hints, and child schemas outside the host. Filament and Livewire still own field state, validation, authorization, and HTTP responses.
- Expect Alpine directives and magic properties not to be injected into React, Vue, or Svelte templates, and no framework adapters to exist for uploads, actions and modals, or sibling-state subscriptions; access to `$wire` does not make those APIs reactive in the framework.
- Keep sensitive data out of renderer URLs and errors, since renderer diagnostics include them; clean up resources yourself when mounting fails before returning the lifecycle methods; manage ordering and cancellation of asynchronous updates yourself, because Filament does not serialize them or await cleanup before remounting.
- Render the field's `->toEmbeddedHtml()` output in a custom `->view()` of a `HasJsRenderer` field to keep its JavaScript renderer, since a custom view replaces the default output and does not mount it; never add another field wrapper around that output.
- Set `protected bool $shouldRenderRequiredMarkDescription = false` on a custom field only while its control exposes its required state separately (for example through the native `required` attribute): it omits the required marker's screen-reader text, but adds no validation or accessibility attributes to your control; override `shouldRenderRequiredMarkDescription()` when the decision depends on the rendered control's configuration.
- Check whether the inherited marker-description behavior is still appropriate when replacing the control markup of a field that extends a built-in field.
- Mark only the methods JavaScript must call with `#[Exposed]`, and validate client-supplied arguments and authorize sensitive operations inside each one, because the attribute does not authorize access; exposed methods stay callable when the field is disabled, so check `$this->isDisabled()` before a method changes the field's value when it must respect the disabled state.
- Pass exposed methods a JSON-serializable object keyed by PHP parameter name, and expect the returned promise to resolve to `null` when the component or method is missing; each call makes a Livewire request that can send pending deferred edits regardless of `->live()`. In a framework, handle request failures, and avoid updating the component if it was destroyed while awaiting the response.
- Use the PHP method's casing in JavaScript, and never register Alpine magics with the same names as your exposed methods; built-in utility and Alpine magic names are reserved, so a method named `get` is available through `$callSchemaComponentMethod()` without replacing `$get()`.
- Expect calling an exposed method to re-render the Livewire component by default; add Livewire's `#[Renderless]` attribute when the method only returns data and changes no state or PHP props that need rendering, though other pending updates or calls in the same request may still require rendering.

## Validation

> References: https://filamentphp.com/docs/5.x/forms/validation.md

- Import `Filament\Forms\Components\TextInput`.
- Prefer a dedicated validation method wherever one exists, because some default Laravel rules rely on the correct attribute names and do not work when passed via `->rule()` or `->rules()`.
- Expect `->exists()` to search the form's model when one is registered, and the field name as the column, by default; it does not use the Eloquent model, so global scopes are not applied (a soft-deleted record with the same value passes) and Filament's multi-tenancy does not scope it to the current tenant. Use `->scopedExists()` instead to query through the model with its global scopes, including soft deletes and multi-tenancy.
- Expect `->unique()` to use the form's Eloquent model when it has one, the field name as the column, and to ignore the current record by default (`ignoreRecord: false` stops this); it does not use the Eloquent model, so global scopes are not applied (a soft-deleted record with the same value fails validation) and Filament's multi-tenancy does not scope it to the current tenant. Use `->scopedUnique()` instead to query through the model with its global scopes, including soft deletes and multi-tenancy.
- Group any `orWhere()` conditions inside a `where()` callback in the `modifyQueryUsing` function of `->scopedExists()` or `->scopedUnique()`, so the query's other conditions still apply.
- Expect toggle buttons, checkbox list, radio, and select fields to apply the `->in()` rule automatically from their available options.
- Expect the `->nullable()` rule to be applied by default when the `required` rule is not present.
- Expect `TextInput`, `Textarea`, `MarkdownEditor`, `CodeEditor`, `ColorPicker`, and `OneTimeCodeInput` to reject state a text field cannot hold (arrays, booleans, and objects that are not `Stringable`) automatically, while strings, numbers, and backed enums pass, so an integer set from PHP with `$set()`, `->default()`, or `->formatStateUsing()` is still valid. A `TextInput` with `->numeric()` or `->integer()` uses its numeric validation rules instead, `OneTimeCodeInput` also validates that its state is numeric with the configured number of digits (leading zeroes preserved), and `RichEditor` does not check its state type; customize this check's message with `->validationMessages(['string' => '...'])`.
- Call `->string()` when the state must be a PHP string, for example before comparing it to a string database column; like Laravel's `string` rule, it rejects numbers, including the values of integer-backed enums.
- Wrap a closure rule in another function that returns it when injecting utilities such as `$get` into a custom rule passed to `->rules()`.
- Expect validation messages to be rendered as plain text by default to prevent XSS; `->allowHtmlValidationMessages()` opts the field out of escaping, so make sure every message, including those from custom rules or translations, is safe to render.
- Expect a field that is not saved to still be validated; call `->validatedWhenNotDehydrated(false)` to disable its validation.
- Call `->validatedWhenNotDehydrated(false)` on a layout component, such as a section, that is disabled or not saved to skip validation for every field inside it, since the method applies to the component that is not saved.

---

## Project Conventions

### Write field copy in the app's language

> Extends:
>
> - [Overview](#overview)
> - [Validation](#validation)
> - [Import action](actions.md#import-action)

- Give every field an explicit `->label()`, except a field inside a `FusedGroup`, whose group carries the label; write labels, placeholders, helper text, and validation messages in the language sibling fields already use, not the docs' English.
- Give every text-like field a `->placeholder()` holding a realistic example value in the stored format, except a field with a `->default()` value and a `->password()` field.
- Give every validation rule on a field a matching `->validationMessages()` entry.
- Keep a model's messages in one `public const array MESSAGES` of `{Plural}/Helpers/ValidationHelper.php`, keyed field → rule, and pass each field its entry: `->validationMessages(ValidationHelper::MESSAGES['title'])`. When the model has an importer, its columns read the same entries, so a form and an import refuse a value with the same text.

### Re-apply a disabled field's saved value on the server

> Extends: [Overview](#overview)

A field that is both `->disabled()` and saved still reaches the server from the browser, so a crafted payload can store a value the form never offered.

- Overwrite every field that is both `->disabled()` and `->dehydrated()` from its server-side source in the page's `mutateFormDataBeforeCreate()` and `mutateFormDataBeforeSave()`, through one helper the form's live sync also uses, so the browser value never reaches the database.
- Never make a `->relationship()` select such a field unless its foreign key is fillable and the server value is not `null`: the select sets the key on the record itself when relationships are saved, so otherwise the submitted key is saved despite the overwrite. Keep such a select unsaved (`->disabled()` without `->dehydrated()`, or `->saved(false)`) and fill the key from its server-side source instead.

### Cap every text input at its column length

> Extends:
>
> - [Text input](#text-input)
> - [Textarea](#textarea)

- Call `->maxLength()` on every `TextInput` with the column's length (`255` for a `string` column), except an `->integer()` or `->numeric()` field, a field whose format rule already fixes its length (`digits:5`, a custom format rule), and a `->password()` field.
- Call `->maxLength()` on every `Textarea`: the column's length for a `string(…, N)` column, the spec's limit when it is stricter, and otherwise `16383` for a `text` column, through one shared constant, so an oversized value fails validation instead of the database insert. A `text` column holds 65,535 bytes and a utf8mb4 character takes up to 4, while `->maxLength()` counts characters: a limit of 65,535 lets multibyte text pass validation and then fail the insert. Give the import column the same `max` rule.
- Call `->string()` on every free-text `TextInput` and every `Textarea`; a field typed by `->email()`, `->tel()`, `->url()`, `->integer()`, `->numeric()`, or a format rule needs none.

### Trim typed text in every text field

> Extends:
>
> - [Text input](#text-input)
> - [Textarea](#textarea)

- Turn on `->trim()` for every `TextInput` and `Textarea` once in a service provider with `configureUsing()`. Livewire exempts its requests from Laravel's `TrimStrings` middleware and Filament trims no field by default, while an import column trims its cell, so an untrimmed form stores a different value than an import of the same text.
- Leave password inputs untrimmed: `->trim(fn (TextInput $component): bool => ! $component->isPassword())`.
- Clean invisible characters in the same provider, through one helper every import column shares: remove Unicode format characters (`\p{Cf}`: zero-width space, byte order mark, soft hyphen) anywhere, turn every Unicode space (`\p{Zs}`, the non-breaking space included) into a plain space, write every line break (`\r\n` or a lone `\r`) as `\n`, then trim; a `Textarea` keeps its line breaks. Apply it with both `->mutateStateForValidationUsing()` and `->mutateDehydratedStateUsing()`, skipping passwords, so the validated and the saved value match, and store text that cleans to nothing as `null`, as a blank import cell is. Pasted text brings these characters, and a case- and accent-insensitive collation ignores them when comparing, so a value holding one matches the clean value and silently replaces it.
- Clean a `TextInput`, which holds one line, further: turn every control character (`\p{Cc}`: line feed, carriage return, tab) and every Unicode line or paragraph separator (`\p{Zl}`, `\p{Zp}`) into a space, then collapse each run of spaces into one. A collation keeps a doubled space, a tab, or a line break distinct, so a name holding one would pass a unique rule and be stored beside the clean name as a near-duplicate. Give the import columns the same one-line cleanup by default, and the multi-line one only to a column that fills a `Textarea`.
- Compare a value read from another field with `$get()` (which applies at most `->trim()`, never the cleanup) in a rule, such as a composite unique check, only after the same cleanup the field applies on save; otherwise a character the cleanup removes but the collation keeps passes validation and then trips the unique index.
- Expect the edges to differ without that helper: `->trim()` uses `Str::trim()`, which strips invisible characters at both ends, while an import column trims its cell with PHP's `trim()`, which does not. Put the helper in the import columns' global `->castStateUsing()` too, returning `null` for a cell it leaves empty.

### Make every select searchable

> Extends: [Select](#select)

- Call `->searchable()` on every `Select`, and `->preload()` on every relationship select.
- Order and cap every relationship select's options in the `modifyQueryUsing` argument of `->relationship()`, through one shared helper that applies `->orderBy(<title column>)->limit(20)` and is combined with any scoping `where()`: `->relationship(name: 'category', titleAttribute: 'name', modifyQueryUsing: SelectRelationshipQueryHelper::orderedLimit())`. Give a select with custom search results the same cap with `->optionsLimit(SelectRelationshipQueryHelper::OPTIONS_LIMIT)`.
- Never chain both `->options()` and `->relationship()` on one select.

### Reject a non-scalar state on every single-value select

> Extends:
>
> - [Select](#select)
> - [Validation](#validation)

Filament's option state cast turns a tampered array into `null`, so the default `in()` rule sees a blank state and skips, while `->required()` passes on the raw array and the record saves with a `null` key. This is source-confirmed; re-check it on each Filament upgrade.

- Register one shared rule on every single-value `Select` with `Select::configureUsing()` in a service provider's `boot()`, conditioned at validation time so a later `->multiple()` call still excludes the field:

```php
Select::configureUsing(fn (Select $select) => $select->rule(
    new SingleOptionValue,
    fn (Select $component): bool => ! $component->isMultiple(),
));
```

- Let the rule accept a scalar, a backed enum, or a `Stringable` (the types the cast accepts) and fail anything else with the field's invalid-selection message, written in the app's language through `:Attribute`.
- Cover the rule in one `tests/Unit/` file, and give a module's required relationship select a tampered-array test.

### Reject anything but a list of options on every multi-value select

> Extends:
>
> - [Select](#select)
> - [Validation](#validation)

Since Filament 5.12, every multi-value select also gets an `array` rule, which rejects a bare scalar; before that, its option state cast wrapped one into a one-item list and saved an option the field never offered. The same cast still silently drops a nested array item, so `[[5]]` leaves no state for the `in()` rule on `{field}.*` to reject, passes `array` and `->required()` on the raw value, and saves no option at all. This is source-confirmed; re-check it on each Filament upgrade.

- Register one shared rule on every multi-value `Select` beside the single-value one, conditioned at validation time so the `->multiple()` call decides which rule applies:

```php
Select::configureUsing(fn (Select $select) => $select
    ->rule(new SingleOptionValue, fn (Select $component): bool => ! $component->isMultiple())
    ->rule(new MultipleOptionValues, fn (Select $component): bool => $component->isMultiple()));
```

- Let the rule accept `null` or a list whose every item is a scalar, a backed enum, or a `Stringable` (the item types the cast keeps) and fail anything else with the field's invalid-selection message, written through `:Attribute`.
- Key a multi-value select's option message as `'*.in'` in `->validationMessages()`: Filament prefixes each key with the field's state path, and the `in()` rule sits on `{field}.*`.
- Give any other multi-value option field (`CheckboxList`, `ToggleButtons` with `->multiple()`) the same rule when one is added; they share the `{field}.*` path.
- Cover the rule in one `tests/Unit/` file, and give a module's multi-value select a bare-scalar and a nested-list test.

### Render every radio and toggle inline with a default

> Extends:
>
> - [Toggle](#toggle)
> - [Radio](#radio)

- Call `->inline()` and `->default()` on every `Radio`; take its options from a backed enum with `->options(Status::class)` and default to one of its cases (`->default(Status::Draft)`), unless the options come from a helper or constant.
- Call `->inline(false)` and an explicit `->default(false)` or `->default(true)` on every `Toggle`.

### Compare sibling dates through one null-safe reader

> Extends:
>
> - [Date-time picker](#date-time-picker)
> - [Validation](#validation)

- Give every date-comparison rule (`->after()`, `->afterOrEqual()`, `->beforeOrEqual()`) and picker bound that depends on another field a closure that reads the sibling through one shared helper: `->afterOrEqual(fn (Get $get): ?string => ReferenceDateHelper::from($get, 'published_at'))`.
- Let the helper return `null` while the sibling is empty or its state cannot be read (`$get()` on a date picker throws `InvalidFormatException` or `TypeError` on a tampered value), so Filament skips the rule and the sibling field reports its own error instead of the dependent field showing a misleading one.

### Reject a date picker state the parser reads as another date

> Extends:
>
> - [Date-time picker](#date-time-picker)
> - [Validation](#validation)

Laravel's `date` rule accepts any string PHP's lenient parser understands, and the date cast stores whatever the parser makes of it: a five-digit year a native date input lets the user type is stored as another year, and a tampered relative suffix as another day, without an error.

- Register on every `DatePicker` with `DatePicker::configureUsing()` in a service provider's `boot()` a rule that passes only a `Y-m-d` string that round-trips through `DateTimeImmutable::createFromFormat('!Y-m-d', $value)`, and fails with the field's own `date` message, read at validation time from `$component->getValidationMessages()['date']`. Leave a string the `date` rule already rejects to that rule, so the field never shows two messages.
- Keep every `DatePicker` on its default `Y-m-d` storage format; never set `->format()`, which that rule would reject.
- Register in the same call a floor-date rule that refuses a date before the earliest date any record can hold, and give every import date column the same rule and message, so a form and an import refuse the same dates.
- Cover both rules in `tests/Unit/Rules/`.

### Bound a past-only date by today through a closure

> Extends: [Date-time picker](#date-time-picker)

- Bound a date that cannot lie in the future (a birth date, a decree date) with `->maxDate(fn (): string => now()->format('Y-m-d'))`, so the bound is read from the application clock on each evaluation and tests can freeze it.

### Fill a nested resource's parent key on the server

> Extends: [Hidden](#hidden)

A hidden field's value comes back from the browser, so a tampered Livewire payload can repoint the record or the rules that read it.

- Fill every `Hidden` field from one server-side resolver in both `->default()` and `->dehydrateStateUsing()` (with `->dehydrated()`), taking the value from the record on edit and from the parent page or owner record on create, never from the submitted state.
- Fill the parent foreign key of a nested resource form through one shared component built that way, subclassed per parent with only the key column and the route parameter (`abstract class ParentIdHidden` → `CategoryIdHidden`).
- Read the parent key in rules, option queries, defaults, and visibility closures through the component's static `CategoryIdHidden::resolve($record, $livewire)`, never with `$get('category_id')`.
