---
name: navigation
description: "Rules for panel configuration, navigation, custom pages, the user menu, and clusters."
paths:
    - "app/Providers/Filament/*PanelProvider.php"
    - "app/Filament/Enums/*.php"
    - "app/Filament/Resources/**/*Resource.php"
    - "app/Filament/Pages/**/*.php"
references:
    - https://filamentphp.com/docs/5.x/panel-configuration.md
    - https://filamentphp.com/docs/5.x/navigation/overview.md
    - https://filamentphp.com/docs/5.x/navigation/custom-pages.md
    - https://filamentphp.com/docs/5.x/navigation/user-menu.md
    - https://filamentphp.com/docs/5.x/navigation/clusters.md
---

# Navigation

## Panel configuration

> References: https://filamentphp.com/docs/5.x/panel-configuration.md

- Import `Filament\Panel`.
- Register every panel configuration file, which is a Laravel service provider, in `bootstrap/providers.php` (Laravel 11 app structure and above) or `config/app.php` (Laravel 10 and below): Filament attempts to do this for you, and an error when accessing the panel probably means that process failed.
- Make sure `routes/web.php` does not already define the `''` or `'/'` route when setting `->path('')`, since that route takes precedence.
- Expect Filament to respond to requests from all domains by default; call `->domain()` to scope a panel to a specific domain.
- Call `Filament::setCurrentDomain()` with one of the panel's registered domains before generating panel URLs outside an HTTP request, such as in a console command or queued job, when the panel uses `->domains()` to register multiple domains; it changes the URL-generation context, not the panel's domain configuration, and passing `null` clears that context once you have finished generating URLs.
- Expect `->bootUsing()` to run on every request within its panel, from middleware, after all service providers have been booted; with multiple panels, only the current panel's `->bootUsing()` runs.
- Expect SPA mode to navigate every URL on the current request's domain with `wire:navigate` by default; URLs passed to `->spaUrlExceptions()` must exactly match the URL the user navigates to, including the domain and protocol, unless they use `*` as a wildcard.
- Return the URLs from a function passed to `->spaUrlExceptions()` when they come from a resource's `getUrl()`: `getUrl()` requires the panel to be registered, and the configuration runs too early in the request lifecycle for that, while a function is resolved once the panel has been registered.
- Use prefetching (`->spa(hasPrefetching: true)`) judiciously, particularly when the app has pages with large amounts of data or complex queries: prefetching heavy pages can increase bandwidth usage and server load, especially when users hover over many links in quick succession; prefetching respects the URLs passed to `->spaUrlExceptions()`.
- Expect `->unsavedChangesAlerts()` to apply to the Create and Edit pages of a resource and to open action modals, except action modals with a disabled schema, such as the read-only `ViewAction` modal.
- Expect Filament not to wrap operations in database transactions by default; enable `->databaseTransactions()` for every operation only once you have tested that your operations are safe to be wrapped in a transaction.
- Opt a specific action out of panel-wide transactions with `->databaseTransaction(false)` and a page such as Create or Edit with `protected ?bool $hasDatabaseTransactions = false`, or, instead of enabling them everywhere, opt specific actions in with `->databaseTransaction()` and pages with `$hasDatabaseTransactions = true`.
- Expect assets passed to `->assets()` to be loaded only on pages within that panel, not in the rest of the app, and run `php artisan filament:assets` before they can be used.
- Expect middleware passed to `->middleware()` or `->authMiddleware()` to run only when the page is first loaded, not on subsequent Livewire AJAX requests, by default; pass `isPersistent: true` to run it on every request.
- Expect Laravel Echo to connect automatically for every panel when credentials are set up in the published `config/filament.php`; call `->broadcasting(false)` to disable that connection in a panel.
- Expect Filament to grant access to a resource when its model's policy or the policy method for the action does not exist, by default; enable `->strictAuthorization()` to throw an exception instead.
- Expect Filament, when Laravel's debug mode is disabled, to replace Livewire's full-screen error modals with flash notifications, and HTTP `419` responses, including expired sessions and release token mismatches, to use Livewire's built-in page expiry handling instead by default, prompting users to refresh the page.
- Expect an HTTP status code passed to `->hiddenErrorNotification()` to still be caught by Filament with no notification shown, and one passed to `->disabledErrorNotification()` to fall back to Livewire's built-in error handling for that status code.
- Make sure users know they need to refresh an expired page, rather than retry the same action, when registering an error notification for HTTP `419` responses with `->registerErrorNotification()` or hiding it with `->hiddenErrorNotification()`: either replaces Livewire's refresh prompt.

## Overview

> References: https://filamentphp.com/docs/5.x/navigation/overview.md

- Import `Filament\Panel`, `Filament\Support\Icons\Heroicon`, `Filament\Navigation\NavigationGroup`, `Filament\Navigation\NavigationItem`.
- Expect Filament to register a navigation item for each resource, custom page, and cluster by default.
- Keep the `$navigationLabel` property a string; return an `Htmlable` object, such as an `HtmlString`, from `getNavigationLabel()` to render HTML in a navigation item label.
- Escape any dynamic content with `e()` before including it in an `HtmlString` used as a navigation item or navigation group label: strings are rendered as text, including in collapsed sidebar tooltips, and only `Htmlable` labels are rendered as trusted HTML.
- Keep the `$navigationGroup` property of resources and pages set to the group's string identifier or a `UnitEnum` case, never an `Htmlable` object; for an HTML group label, use a keyed `->navigationGroups()` entry, whose array key identifies the group while the `HtmlString` passed to `NavigationGroup::make()` controls its display label, so the display markup is not used as the group identifier.
- Expect a `NavigationGroup`'s `->extraSidebarAttributes()` to apply to its navigation group elements in the sidebar, and `->extraTopbarAttributes()` only to topbar navigation group dropdowns when using top navigation; pass `merge: true` to either to retain previous attributes, and when merging, each callback registration is evaluated separately, even if the same callback is registered more than once.
- Restrict access with resource authorization or page authorization, never with `shouldRegisterNavigation()` or `$shouldRegisterNavigation = false` alone: they only hide the link from the sidebar and do not prevent a user from typing the URL directly.
- Expect `->navigation()` with a `Filament\Navigation\NavigationBuilder` callback to override Filament's automatically generated navigation items; passing `false` disables navigation entirely, and a closure returning `false` hides the navigation while one returning `true` renders the default auto-discovered items.
- Dispatch a `refresh-sidebar` or `refresh-topbar` browser event (with `$this->dispatch()` in a Livewire component, `$livewire->dispatch()` in an injected closure, or from JavaScript) to update the sidebar or topbar: once a page is loaded, they are not reloaded until the user navigates away or clicks a menu item that triggers an action.

## Custom pages

> References: https://filamentphp.com/docs/5.x/navigation/custom-pages.md

- Override the static `canAccess()` method of a page class to control both which users see the page in the navigation and which users can visit the page directly.
- Re-query and authorize a model stored in a public Livewire property of a page, such as `$post`, before using it in an action, including any tenant or ownership restrictions your application requires, and authorize access to the edit route it links to separately: the page's `canAccess()` method does not authorize that model, and Filament does not re-query it on later requests.
- Add `#[Locked]` to the public properties that hold server-provided data, such as `$defaultAction`, `$defaultActionArguments`, a widget property filled from the page's `getWidgetData()`, or a widget property passed through `make()`, to prevent client-side changes to that data.
- Generate URLs to a page with the static `getUrl()` method of its class instead of constructing them by hand or with Laravel's `route()` helper, which depend on knowledge of the page's slug or route naming conventions; pass URL or query parameters through its array argument, such as `Settings::getUrl(['section' => 'notifications'])`, when the page uses them.
- Expect `getUrl()` to generate a URL within the current panel when the app has multiple panels; pass the panel ID to its `panel` argument for a page associated with another panel.

## User menu

> References: https://filamentphp.com/docs/5.x/navigation/user-menu.md

- Import `Filament\Actions\Action`, `Filament\Panel`.
- Expect the `logout` item to be added to the last group of grouped `->userMenuItems()` by default, at the end of its group by its default `->sort()`; to place it yourself, register it explicitly in any group under the `logout` array key, and adjust its sort to put it elsewhere within the group.
- Customize the profile link at the start of the user menu and the logout link at its end by registering an item under the `profile` or `logout` array key of `->userMenuItems()`, with a function that customizes the `Action` object.
- Pass a function to `->visible()` or `->hidden()` of a user menu item to defer the condition's evaluation until the menu is actually rendered.
- Call `->postToUrl()` together with `->url()` on a user menu item to send a `POST` HTTP request to that URL.

## Clusters

> References: https://filamentphp.com/docs/5.x/navigation/clusters.md

- Expect a cluster to hide the individual navigation items of its resources and pages from the main navigation, replacing them with one item linking to the first resource or page in the cluster and a sub-navigation on each of them.
- Expect resources and pages in a cluster to get a new URL prefixed with the name of the cluster; URLs generated to them as the resource and custom page docs describe should handle this change automatically.
- Tell the panel where cluster classes are located with `->discoverClusters()` in the configuration before creating the first cluster.
- Define the `$cluster` property, set to the cluster class, on every resource and page of the cluster; whatever the directory structure, only that property places them in the cluster, and when a generator command did not create them inside a cluster directory, it is not set for you.

---

## Project Conventions

### Start every panel from the same baseline

> Extends: [Panel configuration](#panel-configuration)

What the panel provider already does wins, unless it breaks an official rule or one of the project's engineering rules (flag that instead of copying it); never introduce a second pattern.

- Call `->sidebarCollapsibleOnDesktop()` on the panel.
- Call `->globalSearch(false)` unless global search is actually wired, and `->userMenuItems([])` unless there is an item to add.

### Declare navigation groups as an enum

> Extends: [Overview](#overview)

- Register navigation groups with `->navigationGroups(NavigationGroup::class)`, a pure enum implementing `HasLabel` whose case order is the group order, instead of scattered `NavigationGroup::make()` objects or bare strings.
- Point every top-level resource's and navigation page's `$navigationGroup` at one of its cases; pages that share a base class set it once there.
- Give every resource and navigation page a `$navigationIcon` from the outlined Heroicon set (`Heroicon::Outlined*`).

### Order the items inside each navigation group

> Extends: [Overview](#overview)

- Set `$navigationSort` on every resource and page of a navigation group that holds more than one item, numbering resources from `1` inside their group; leave it off only when the item is alone in its group.

### Stay on one panel and cluster only shared sub-navigation

> Extends: [Clusters](#clusters)

- Keep a single panel until a real second surface appears.
- Use a cluster only for pages that share one sub-navigation, with `$subNavigationPosition = SubNavigationPosition::Top`; show child records through nested resources (`$parentResource`), not extra navigation levels.
