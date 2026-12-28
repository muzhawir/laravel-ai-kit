---
name: schemas
description: "Rules for schema layout shared by forms and infolists: grids, sections, tabs, wizards, callouts, empty states, prime components, and custom components."
paths:
    - "app/Filament/Resources/**/Schemas/*.php"
    - "app/Filament/Resources/*/*Resource.php"
    - "app/Filament/**/Components/*.php"
references:
    - https://filamentphp.com/docs/5.x/schemas/overview.md
    - https://filamentphp.com/docs/5.x/schemas/layouts.md
    - https://filamentphp.com/docs/5.x/schemas/sections.md
    - https://filamentphp.com/docs/5.x/schemas/tabs.md
    - https://filamentphp.com/docs/5.x/schemas/wizards.md
    - https://filamentphp.com/docs/5.x/schemas/callouts.md
    - https://filamentphp.com/docs/5.x/schemas/empty-states.md
    - https://filamentphp.com/docs/5.x/schemas/primes.md
    - https://filamentphp.com/docs/5.x/schemas/custom-components.md
---

# Schemas

## Overview

> References: https://filamentphp.com/docs/5.x/schemas/overview.md

- Import `Filament\Schemas\Components\Section`, `Filament\Schemas\Schema`, `Filament\Forms\Components\TextInput`.
- Name injected utility parameters exactly as documented (`$get`, `$set`, `$record`, `$operation`, `$livewire`, `$component`); otherwise Filament does not know what to inject.
- Expect `Get` and `Set` to avoid resolving fresh child schemas of the component being evaluated while searching for state by default (cached descendants are still searched), which prevents recursive schema evaluation; to include fresh child schemas, call `->skipComponentsChildSchemasWhileSearching(false)` on the utility before using it, and never disable this protection inside a child schema callback that would resolve itself again.
- Compare the injected `$operation` with the exact full string, never only its suffix or the action's class: it is usually `create`, `edit`, or `view` in a panel resource or relation manager, but in an action modal schema it is the full mounted action name chain, such as `edit` or `manage.edit`.
- Expect a schema's components to be rendered when the page loads by default; a child schema using `->lazyLoaded()` first renders a loading indicator, and only that schema is rendered, in a new request, when the indicator enters the viewport; a lazy schema containing a validation error before it has loaded is loaded automatically to reveal the error.
- Expect a lazy schema inside a concealed component, such as a collapsed section or an inactive tab, not to load until its parent is revealed and it enters the viewport; once loaded, it stays loaded for the lifetime of the Livewire component.
- Give every lazy schema a unique key: it inherits its parent component's key unless `->key()` is called on the child schema itself, so when several child schemas of the same component are lazy, such as a section's content and footer schemas, call `->key()` on each additional schema; repeater item and builder block schemas receive a unique key from their state path automatically.
- Pass `->loadingPlaceholder()` a Blade view, or an `HtmlString` only for trusted HTML; keep the placeholder decorative and free of interactive controls, since Filament hides it from assistive technologies, and never render the schema's components inside it, which would perform the work that lazy loading is intended to postpone.
- Expect headings in a schema to start at level two by default, since schemas are usually rendered below a page's level-one heading; `->rootHeadingLevel()` changes the root heading level of a schema rendered elsewhere in the document hierarchy, nested section headings use the next level automatically, and labelled repeater and builder items also advance the level used by components inside them.
- Call the static `configureUsing()` inside a service provider's `boot()` method to change a component's default behavior globally; a method called on an individual component still overwrites it.
- Expect Livewire's file upload RPC methods to accept uploads to any property path by default in a custom Livewire component built on top of `InteractsWithSchemas`; use the `RestrictsFileUploadsToSchemaComponents` trait to lock them down.

## Layouts

> References: https://filamentphp.com/docs/5.x/schemas/layouts.md

- Import `Filament\Schemas\Components\Grid`, `Filament\Forms\Components\TextInput`, `Filament\Schemas\Components\Fieldset`, `Filament\Schemas\Components\Section`.
- Expect the `$get` utility injected into layout configuration functions to retrieve values from the current schema data without running validation on form fields.
- Expect the injected `$parentRepeaterItemIndex` to be the zero-based index of the nearest containing repeater item or builder block, and `0` when neither exists, the same value as for the first item.
- Expect `Filament\Schemas\Components\Flex` not to use Filament's grid system: it lays out flexible widths with flexbox, controlled by `->grow()` and `->from()`.
- Designate an element as a container with `->gridContainer()`; only once it is a grid container can the element or its children use container breakpoints, such as `@md`, instead of standard breakpoints.
- Expect container queries not to work in browsers that do not support them; to support older browsers, define fallback breakpoints prefixed with `!@` alongside the container breakpoints.
- Expect each call to `->extraAttributes()` on a layout component to overwrite the previous attributes by default; pass `merge: true` to merge them instead; when merging, each callback registration is evaluated separately, even if the same callback is registered more than once.

## Sections

> References: https://filamentphp.com/docs/5.x/schemas/sections.md

- Import `Filament\Schemas\Components\Section`.
- Expect `->persistCollapsed()` to store the collapse state in local storage under an ID generated from the section's heading; call `->id()` with a unique value on a section that has no heading, or on sections sharing a heading that must not collapse together, to prevent an ID conflict.

## Tabs

> References: https://filamentphp.com/docs/5.x/schemas/tabs.md

- Import `Filament\Schemas\Components\Tabs`, `Filament\Schemas\Components\Tabs\Tab`.
- Expect `->disabled()` on a `Tab` to disable its fields, not its header, so the tab can still be opened read-only.
- Keep custom `->id()` values of tabs unique across the page, since they link tab headers to their panels, and use distinct keys for separate tabsets, including nested tabsets with the same tab labels.
- Expect `->lazyLoadedBadge()` to load the badge values in a separate request when the tab bar enters the viewport.
- Return the `->badge()` value from a function when using `->lazyLoadedBadge()`: a raw value such as `badge(Notification::query()->count())` runs the query immediately when the tab is built, defeating lazy loading.
- Set a `->key()` on the `Tabs` component when using `->lazyLoadedBadge()`; without a key, the lazy badge request cannot identify the correct component on the server.
- Expect the content of the active tab with a `->lazyLoaded()` schema to load when it enters the viewport, and the content of an inactive tab not to load until the tab is selected; every lazy schema needs a unique key: keys on the tabs are inherited by their child schemas, and a key on the `Tabs` component namespaces them from other tabs in the same schema.
- Expect the current tab not to be persisted in local storage by default; when calling `->persistTab()`, also pass a unique `->id()` to the tabs component, to distinguish it from all other sets of tabs in the app, since it is the local storage key.
- Expect the current tab not to be persisted in the URL's query string by default; `->persistTabInQueryString()` persists it under the `tab` key unless another key is passed.
- Call `->tabPanels(false)` on `->livewireProperty()` tabs that change a filter instead of showing separate content panels (resource list filters use this mode automatically); for links that navigate to another page, use the tabs Blade component instead.

## Wizards

> References: https://filamentphp.com/docs/5.x/schemas/wizards.md

- Import `Filament\Schemas\Components\Wizard`, `Filament\Schemas\Components\Wizard\Step`.
- Follow the separate setup instructions when adding a wizard to the creation process inside a panel resource or to an action modal; following them ensures the ability to submit the form is only available on the last step of the wizard.
- Expect the current step not to be persisted in the URL's query string by default; `->persistStepInQueryString()` persists it under the `step` key unless another key is passed.
- Throw `Filament\Support\Exceptions\Halt` inside `->afterValidation()` or `->beforeValidation()` of a step to prevent the wizard from loading the next step.
- Expect the content of the active step with a `->lazyLoaded()` schema to load when it enters the viewport, and the content of a later step not to load until the user reaches it; every lazy schema needs a unique key: keys on the steps are inherited by their child schemas, and a key on the `Wizard` component namespaces them from other steps in the same schema.

## Callouts

> References: https://filamentphp.com/docs/5.x/schemas/callouts.md

- Import `Filament\Schemas\Components\Callout`, `Filament\Actions\Action`, `Filament\Support\Icons\Heroicon`.
- Make a dynamically revealed callout (for example, one shown after an action completes) a live region for assistive technology with `->extraAttributes()`, such as `['role' => 'status']`, or `alert` for urgent messages; status variants alone do not make a callout a live region.

## Empty states

> References: https://filamentphp.com/docs/5.x/schemas/empty-states.md

- Import `Filament\Schemas\Components\EmptyState`, `Filament\Support\Icons\Heroicon`.
- Pass a heading to `EmptyState::make()`: an empty state requires one, while `->description()`, `->icon()`, and `->footer()` are optional.

## Prime components

> References: https://filamentphp.com/docs/5.x/schemas/primes.md

- Import `Filament\Schemas\Components\Text`, `Filament\Schemas\Components\Image`, `Filament\Support\Icons\Heroicon`, `Filament\Schemas\Components\Icon`.
- Use prime components, not infolist text entries, to render arbitrary text in a schema: entries are intended to render a label-value detail about an entity, such as an Eloquent model.
- Ensure the HTML is safe to render before passing an `HtmlString` (including Markdown converted with `->toHtmlString()`) to `Text::make()`, since it is rendered as raw HTML; otherwise the application is vulnerable to XSS attacks.
- Provide an accessible label with `->extraAttributes()` (`aria-label`, or `aria-labelledby` referencing text elsewhere on the page) when an `Icon` conveys information that is not also available as text: icons are hidden from assistive technology by default, and a tooltip is used as the accessible label only when neither attribute is present.
- Expect each call to `->extraAttributes()` on a prime component to overwrite the previous attributes by default; pass `merge: true` to merge them instead.

## Custom components

> References: https://filamentphp.com/docs/5.x/schemas/custom-components.md

- Import `Filament\Schemas\Components\Component`, `Filament\Schemas\Components\Livewire`, `Filament\Schemas\Components\View`.
- Install the application's JavaScript dependencies, including Vite, before running `make:filament-schema-component` with a renderer flag, even with `--skip-install`.
- Use a custom field instead of a JavaScript schema component for an input with state binding and validation, and a Blade component when the component needs children: JavaScript schema components do not render child schemas.
- Upgrade incompatible versions of existing dependencies manually, since the generator preserves only compatible ones; when Vite cannot be configured automatically, follow the printed instructions and the Vite module setup; for a plugin, use a published module instead of the application's Vite manifest.
- Compare `$operation` in a schema component's Blade view with the exact full string, never only its suffix or the action's class: it is usually `create`, `edit`, or `view`, but in an action modal schema it is the full mounted action name chain, such as `edit` or `manage.edit`.
- Expect a Livewire component inserted with `Filament\Schemas\Components\Livewire` to access only serializable data, since it is rendered separately: only static data passed to it and the current record are accessible, so it cannot render a child schema, access another component's live state, or access the current Livewire or schema component instance.
- Re-query and authorize models in the public properties of a custom Livewire component, including a record passed into it, and model arguments passed to a lazy component's `mount()` method: it does not inherit the parent component's model scoping or authorization (Filament components such as widgets still run their own documented checks).
- Pass a unique `->key()` to each instance when rendering multiple of the same Livewire component.
- Add `#[Locked]` to a Livewire component property holding server-provided configuration that should not be editable.
- Expect the record passed to a Livewire component to be `null` when it has not been created yet; `->hidden()` hides the component in that case when it must not render without a record.
- Expect schema components not to be Livewire components: defining public properties and methods on a schema component class does not make them accessible in its Blade view as on a Livewire component; a public method is reachable there only as a variable function, such as `$getHeading()`.
- Type a custom component configuration method's parameter and property to accept a `Closure` to allow utility injection, and pass the stored value to `$this->evaluate()` in the getter, which injects utilities into a function or returns a static value.
- Expect only methods marked with `#[Exposed]` (`Filament\Support\Components\Attributes\Exposed`) to be callable from JavaScript, and validate client-supplied arguments and authorize sensitive operations inside each one, because the attribute does not authorize access to the method's data or operations; exposed methods remain callable when the component is disabled, so check `$this->isDisabled()` before a method changes the component's state when it must respect the disabled state.
- Give a custom component a unique `->key()` when adding it to a schema, so Filament can locate it when an exposed method is called.
- Call an exposed method whose name collides with a built-in utility or Alpine magic name through `$callSchemaComponentMethod()`, since those names are reserved, and avoid registering Alpine magics with the same names as exposed methods.
- Pass arguments to an exposed method as an object keyed by PHP parameter name.
- Expect a call to an exposed method to re-render the Livewire component by default; Livewire's `#[Renderless]` attribute added alongside `#[Exposed]` skips the re-render for a method that does not need to update the UI.
- Include `.fi-sc > .fi-sc-liberated > ...` in custom CSS that targets the output of a component using `->liberatedFromContainerGrid()` as a direct child of `.fi-sc`, since its contents are wrapped in a `.fi-sc-liberated` scope with `display: contents`.
- Expect Filament not to bundle a JavaScript framework: the application owns the renderer and its dependencies.
- Give each `Filament\Schemas\Components\JsComponent` instance a unique `->key()`; instances can share a renderer without sharing their local state.
- Pass only trusted renderer URLs or `Filament\Support\RawJs` code to `->renderer()`, and never let user input choose modules or generate executable code: renderers are not sandboxed and must comply with the application's CSP and cross-origin policy, so validate and authorize requests in PHP.
- Export from each renderer a mount function receiving `host`, `props`, and `utilities`, render inside `host`, and return `update(props)` and `destroy()` methods; when creating the files manually, follow the Vite module setup to compile the entry file.
- Give a Svelte 5 mount entry the `.svelte.js` extension, which allows the Svelte compiler to process `$state`.
- Pass only JSON-serializable data intended for the browser to `->rendererConfiguration()`, never secrets; treat `props.configuration` as read-only, since modifying it does not write back to PHP.
- Use `->live()` on the source field when a `->rendererConfiguration()` that reads it must update the renderer, which receives changed configuration through `update(props)` without remounting: deferred edits wait for the next render, and requests that skip this component, including partial renders of other components, do not update its configuration.
- Override `getRendererConfiguration(): array` (default `[]`) instead of calling `->rendererConfiguration()` for a reusable component using `Filament\Schemas\Components\Concerns\HasJsRenderer`.
- Expect `utilities.$get()` and `utilities.$set()` to use paths relative to the component's container unless `isAbsolute` is `true`, `$set()` to be deferred unless `isLive` is `true`, and neither to apply a target field's read-only configuration or state binding modifiers.
- Expect neither `utilities.$state` nor `$get()` to subscribe the framework to changes; treat `utilities.$state` as read-only and use PHP configuration for reactive values.
- Keep `utilities` intact when passing it into framework state, since spreading or destructuring it captures the current values of its `$state` and `$wire` getters; `$get` and `$set` may be destructured, but alias them in Svelte, where local names beginning with `$` are reserved.
- Expect the same exposure and authorization rules as in Blade when calling exposed methods through `utilities`; call methods on the owning Livewire component with `utilities.$wire.$call()`, handling request failures and no longer using `utilities` once the renderer is destroyed.
- Declare PHP method signatures in renderer types yourself, and use `import type`; configuration is deeply read-only in TypeScript, not frozen at runtime; `$wire` includes `$call()`, `$get()`, and `$set()`, so extend its type locally for other Livewire APIs.
- Expect configuration changes to call `update(props)`, a changed renderer URL or ID to remount the component, and removal to call `destroy()`, including when mounting finishes after removal.
- Make your initial UI exist when your mount function returns: Filament awaits the mount function before revealing the renderer, but does not wait for effects, asynchronous descendants, data fetching, or Suspense to finish, and a rendered fallback counts as initial UI.
- Clean up subscriptions, event listeners, and framework roots in `destroy()`, including when the host is already detached, and stop DOM work synchronously even if cleanup returns a promise; order or cancel asynchronous work inside the renderer, since Filament does not serialize updates or wait for asynchronous cleanup before remounting.
- Pass `->loadingPlaceholder()` a Blade view or an `Htmlable` containing only trusted HTML, and keep that HTML decorative and noninteractive: Filament renders it outside the Livewire-ignored `host`, hides it from assistive technologies, supplies an accessible loading status, and leaves it visible if the Async Alpine download fails.
- Render only inside `host`, which Livewire ignores, and keep child schemas and server-rendered actions outside the component; pass serializable PHP data through `->rendererConfiguration()`, since Blade slots and PHP objects are not available in framework templates.
- Use framework events or the supplied utilities, not Alpine directives or magic properties, inside a renderer: access to `$wire` does not automatically integrate uploads, actions, modals, or reactive state into the framework.
- Expect renderer errors logged to the console (phase, state path, renderer, and error) to possibly expose sensitive information, since error objects and renderer URLs may contain it.
- Clean up resources yourself when mounting fails before the lifecycle methods are returned, and handle errors in event handlers and independently scheduled work inside the renderer: Filament does not provide a framework error boundary.
- Render `$schemaComponent->toEmbeddedHtml()` in a custom `->view()` of a `HasJsRenderer` component to keep its JavaScript renderer, since the custom view replaces the default output and does not mount it; keep any additional Blade content outside the renderer's `host`.
- Implement `getRenderer()`, and optionally `getRendererConfiguration()`, in a reusable component that extends `Component` and uses `HasJsRenderer`; it needs neither a Blade view nor to extend `JsComponent`.

---

## Project Conventions

### Keep schema closures one expression

> Extends: [Overview](#overview)

Applies `resources.md` → "Keep Filament classes declarative" to forms and infolists.

- Keep a component closure to one arrow-function expression or a one-line helper call; never a `function () { … }` body.
- Extract an `->options()` or `relationship(modifyQueryUsing:)` query a table filter reuses, an `->afterStateUpdated()` that recomputes several fields, a closure rule with lookups, a `->unique(modifyRuleUsing:)` scope (to the resource's `ValidationHelper`), and a branching or aggregating `->state()`.
- Keep layout (`Section`, `Grid`, `->columns()`) in the schema: extract logic, not structure.

### Lay schemas out by resource shape

> Extends:
>
> - [Layouts](#layouts)
> - [Sections](#sections)

Shapes are defined in `resources.md` → "Pick one of four resource shapes".

- Modal resource: put fields directly in the form's `components()`, with `->columnSpanFull()` where a field needs the full modal width; no `Section` in the form.
- Page resource: wrap fields in `Section::make()->heading(...)->schema([...])->columns(2)->columnSpanFull()`.

### Head every data section explicitly

> Extends: [Sections](#sections)

- Give every `Section` an explicit `->heading()` in the app's language.
- In a form, head a single data section with the resource's model label ("Post data"), never a generic heading; once fields span several sections, give each a specific heading ("Identity", "Address").

### Collapse data sections by count and size

> Extends: [Sections](#sections)

- Call `->collapsible()` on every data section, whatever its size, when a form has two or more.
- Keep a single data section open in a form whatever its size.
- Never call `->collapsed()` in a form; filter modals and the import filling guide are the only exceptions (`tables.md` → "Group filters into sections", `actions.md` → "Guide the operator through one filling-guide section").

### Lay every resource infolist out in tabs

> Extends: [Tabs](#tabs)

- Wrap every resource infolist's entries in one `Tabs::make(...)->columnSpanFull()` with its tabs built by `Tab::make(...)->schema([...])`; never lay resource infolist entries out in `Section` components.
- Order the tabs with the data tabs first — one generic data tab when all entries belong to one group, or module-specific tab headings when they span several groups — and one timestamps tab last.
- Give each tab `->columns(2)`, using `->columns(1)` only for a tab whose single full-width entry needs the whole width.
- Put `created_at` and `updated_at` entries in the timestamps tab with explicit labels in the app's language, `->dateTime(format: 'd F Y - H:i')`, and `->placeholder('-')`; on a soft-deleting model add `deleted_at` with `->visible(fn (Post $record): bool => $record->trashed())` and make that tab's `->columns()` return 3 while trashed and 2 otherwise; drop the `deleted_at` entry on a model without soft deletes:

```php
Tabs::make('Details')
    ->columnSpanFull()
    ->tabs([
        Tab::make('Details')
            ->schema([
                TextEntry::make('title')->label('Title'),
            ])
            ->columns(2),
        Tab::make('Timestamps')
            ->schema([
                TextEntry::make('created_at')->label('Created at')->dateTime(format: 'd F Y - H:i')->placeholder('-'),
                TextEntry::make('updated_at')->label('Updated at')->dateTime(format: 'd F Y - H:i')->placeholder('-'),
                TextEntry::make('deleted_at')
                    ->label('Deleted at')
                    ->dateTime(format: 'd F Y - H:i')
                    ->placeholder('-')
                    ->visible(fn (Post $record): bool => $record->trashed()),
            ])
            ->columns(fn (Post $record): int => $record->trashed() ? 3 : 2),
    ]);
```

### Build every callout as a shared component class

> Extends: [Callouts](#callouts)

- Build each callout a resource schema shows in its own class under a `Components/` folder (`Components/PostAuthorCallout.php`) whose static `make()` returns the configured `Callout` with `->columnSpanFull()`; never write `Callout::make()` inline in a form or infolist.
- Place the callout first in `components([...])`.
- Show the owner record's identity through one shared callout on every form and infolist of a resource nested under that owner, including create; on create, resolve the owner from the page's parent record (`getParentRecord()`), and hide the callout only when no owner can be resolved.
