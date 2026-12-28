---
name: widgets
description: "Rules for widgets, stats overview widgets, and chart widgets."
paths:
    - "app/Filament/Widgets/*.php"
    - "app/Filament/Pages/*.php"
    - "app/Filament/Clusters/**/*.php"
references:
    - https://filamentphp.com/docs/5.x/widgets/overview.md
    - https://filamentphp.com/docs/5.x/widgets/stats-overview.md
    - https://filamentphp.com/docs/5.x/widgets/charts.md
    - https://filamentphp.com/docs/5.x/widgets/custom-widgets.md
---

# Widgets

## Overview

> References: https://filamentphp.com/docs/5.x/widgets/overview.md

- Import `Filament\Pages\Dashboard\Concerns\HasFiltersForm`, `Filament\Panel`.
- Replace the original Dashboard page before customizing the widgets' grid or adding dashboard filters: extend `Filament\Pages\Dashboard` in `app/Filament/Pages/Dashboard.php`, remove the original `Dashboard` class from the panel configuration with `->pages([])`, and register the new class in `->pages()` manually when `->discoverPages()` does not discover the directory it is in.
- Define `$routePath` on each extra dashboard, otherwise it is at `/`.
- Expect the primary dashboard shown to a user to be the first one they have access to (controlled by `canAccess()`), according to the navigation sort order, where dashboards default to `-2`; control a custom dashboard's order with `$navigationSort`.
- Expect Filament to check a widget's static `canView()` method, which a widget may override to conditionally hide itself, before the widget's `mount()` method runs, including when a lazy widget loads, and before subsequent Livewire updates, returning a 403 response when access is denied, and dashboard and resource pages filter out denied widgets before mounting them.
- Keep sensitive work out of a widget's `boot()` and lazy `placeholder()` methods, which can run before the `canView()` check, or authorize that work separately.
- Return a Blade view, an `Illuminate\Support\HtmlString` containing trusted HTML, or `null` (the default spinner and loading text) from a lazy widget's `getLoadingPlaceholder()`, keeping the content decorative and free of interactive controls: Filament preserves the widget's section, grid position, and accessible loading announcement, and hides the custom content from assistive technologies. When overriding Livewire's `placeholder()` instead to replace the entire placeholder view, including its outer section, make your view responsible for the loading announcement and grid layout.
- Expect a dashboard filters form (the `HasFiltersForm` trait and a `filtersForm()` method on the replacement dashboard page) to reload every widget with the new data whenever the filters are updated.
- Add the `Filament\Widgets\Concerns\InteractsWithPageFilters` trait to widget classes that require data from the dashboard filters, to read the raw filter data from `$this->pageFilters`.
- Ensure `$this->pageFilters` data is valid before using it: it always reflects the current filters form data and is not validated, since it is available live and not intended for anything other than querying the database.
- Expect data from a `Filament\Pages\Dashboard\Actions\FilterAction` (used with the `Filament\Pages\Dashboard\Concerns\HasFiltersAction` trait instead of `HasFiltersForm`, and registered in `getHeaderActions()`) to be validated before being passed to the widget, the widgets not to update until the user clicks the "Apply" button, and canceling the modal to discard the user's changes; `InteractsWithPageFilters` still applies.
- Expect dashboard filters to persist in the user's session between page loads by default, separately for each tenant when using tenancy; set `$persistsFiltersInSession` to `false` or override `persistsFiltersInSession()` in the dashboard page class to disable it.
- Expect two widgets to be displayed on the dashboard by default; disable them by updating the panel's `->widgets()` array (`->widgets([])`).

## Stats overview widgets

> References: https://filamentphp.com/docs/5.x/widgets/stats-overview.md

- Import `Filament\Widgets\StatsOverviewWidget\Stat`.
- Escape the `$` of `$dispatch()` in a double-quoted `->extraAttributes()` value, since it must be passed directly to the HTML and is not a PHP variable.
- Expect a stat's `->placeholder()` to be displayed only when its value is blank according to Laravel's `blank()` helper: `null` and empty strings are blank, while `0` and `'0'` are not.
- Expect a placeholder set through the static `Stat::configureUsing()` in a service provider's `boot()` method to apply to every stat in the app, with an individual stat's `->placeholder()` still overriding it.
- Style stat charts from a custom theme by setting the `--stat-chart-border-width`, `--stat-chart-line-tension`, and `--stat-chart-fill` CSS custom properties on `.fi-wi-stats-overview-stat` or a parent element, using unitless numbers and the supported keywords, not CSS lengths; the chart takes its colors from the stat's color, so change them in a theme by styling the `.fi-wi-stats-overview-stat-chart-bg-color` and `.fi-wi-stats-overview-stat-chart-border-color` elements with an ordinary `color` declaration.
- Expect the `--stat-chart-` properties to affect only the charts inside stats; chart widgets are styled with their own set, prefixed `--chart-`.
- Expect stats overview widgets to refresh their data every 5 seconds by default; override the `$pollingInterval` property to change the interval, or set it to `null` to disable polling.
- Expect widgets to be lazy-loaded by default, loading only when they are visible on the page; set the `$isLazyLoaded` property to `false` to disable it.

## Chart widgets

> References: https://filamentphp.com/docs/5.x/widgets/charts.md

- Validate `$this->filter` before using it in a query: it is user-controllable, and although the `<select>` element only offers the keys returned from `getFilters()`, a crafted request can set it to any string; check it against the keys of `getFilters()` or use a `match` expression with a safe default, and never interpolate `$this->filter` directly into a raw query.
- Ensure the `$this->filters` data of a chart's `filtersForm()` (with the `Filament\Widgets\ChartWidget\Concerns\HasFiltersForm` trait) is valid before using it: it always reflects the current form data and is not validated, since it is available live and not intended for anything other than querying the database.
- Expect filters using `filtersForm()` to update the chart data immediately as they change by default; set `$hasDeferredFilters` to `true` (or override `hasDeferredFilters()`) to apply filter changes only when the user clicks the "Apply" button; the chart still displays data using the default filter values when the page first loads.
- Expect the "Reset" link of deferred filters to restore all filters to their default values as defined in `filtersForm()` (such as a `->default()` date, not an empty value), and `$this->resetFilters()` to restore the default filter values and refresh the chart data immediately, even when filter updates are deferred.
- Expect the chart widget to render an empty state instead of the chart when `getData()` returns an empty array; override `isEmpty()` to customize when it is rendered.
- Expect chart widgets to refresh their data every 5 seconds by default; override the `$pollingInterval` property to change the interval.
- Expect Filament to recreate the chart with the new configuration, resetting client-side chart state such as datasets hidden using the legend, when the values returned by `getOptions()`, `getColor()`, `getType()`, or `getMaxHeight()` change between renders; changes to `getData()` alone update the existing chart without recreating it.
- Style the canvas-rendered chart from a custom theme by setting its `--chart-` CSS custom properties on `.fi-wi-chart` or a parent element, using unitless numbers and the supported keywords, not CSS lengths such as `3px`; explicit `getOptions()` options for these settings take precedence over the CSS custom properties.
- Set the colors of chart tooltips and of the chart itself by styling their elements with an ordinary `color` declaration (`.fi-wi-chart-tooltip-bg-color`, `.fi-wi-chart-tooltip-text-color`, `.fi-wi-chart-tooltip-border-color`, `.fi-wi-chart-bg-color`, `.fi-wi-chart-border-color`, `.fi-wi-chart-grid-color`, `.fi-wi-chart-text-color`); a tooltip has no border until `--chart-tooltip-border-width` gives it a width.
- Keep the Blade view or `Htmlable` returned from a chart's `getLoadingPlaceholder()` (or `null` for the default) decorative and noninteractive: it is used during server-side lazy loading and again while the chart's JavaScript is loaded and initialized, even when `$isLazyLoaded` is `false`, Filament hides it from assistive technologies and supplies an accessible loading status in the surrounding wrapper, and it stays visible if that JavaScript fails to load or initialize.
- Ensure the widget's description communicates the chart's purpose and important trends or relationships, since Chart.js renders onto a `<canvas>` whose plotted values assistive technologies cannot read; for charts where the summary does not provide an equivalent alternative, `getChartAssistiveContent()` returns additional content that is visually hidden but available to screen readers.
- Avoid links, buttons, and other interactive elements in a `View` or `Htmlable` returned from `getChartAssistiveContent()`, since visually hidden controls would not be apparent to sighted keyboard users; the alternative is rendered from the same Livewire request as the chart, so `getCachedData()` keeps it synchronized with the chart's data and applied filters.
- Map the meaningful labels, values, units, and annotations explicitly in the accessible alternative for tuple or object data points, custom parsing keys, mixed dataset types, and plugins that transform data in the browser; for a large dataset, prefer a concise summary or a meaningful subset over a long, visually hidden table, and provide the complete data as a separate visible interface when users need to explore or download it.
- Expect Filament to update the accessible alternative on polling or filtering without announcing the replacement; when an update must be announced immediately, provide a concise, appropriately throttled live region in the alternative instead of making the complete table a live region.
- Initialise `window.filamentChartJsPlugins` (and `window.filamentChartJsGlobalPlugins`) with `??= []` before pushing onto it, so JavaScript files that register Chart.js plugins, especially those from Filament plugins, do not overwrite each other, regardless of the order they are booted in.
- Build the JavaScript file registering Chart.js plugins with Vite (include it in the `input` array of the Vite configuration), then register it in a service provider's `boot()` method with `FilamentAsset::register()` (`Filament\Support\Facades\FilamentAsset`) as a `Filament\Support\Assets\Js` asset marked `->module()`, since Filament needs to know to include it when rendering chart widgets.

## Custom widgets

> References: https://filamentphp.com/docs/5.x/widgets/custom-widgets.md

- Register or discover a generated widget class in the panel like any other widget.
- Include styles that Vite extracts from a renderer through the application's stylesheet or register them separately, since importing the renderer does not load that CSS.
- Return JSON-serializable data from `getRendererConfiguration()`, which the renderer receives as `props.configuration`, and use the entry extension generated for your framework in `getRenderer()`.
- Expect Filament to pass changed `getRendererConfiguration()` data to the renderer's `update()` method without remounting it when the widget re-renders, and changing `props.configuration` in JavaScript not to update PHP.
- Include in `getRendererConfiguration()` only data that the current user is authorized to see.
- Add `InteractsWithPageFilters` to read the dashboard's reactive `$pageFilters`, pass only the filter values the renderer needs in `getRendererConfiguration()`, and validate live form filters before using them in a query.
- Use Livewire's `#[Reactive]` attribute to trigger widget updates when other parent-provided properties change.
- Default-export from a renderer module a function receiving `{ host, props, utilities }` that mounts the UI inside `host` and returns an object with `update(props)` and `destroy()` methods.
- Hold the PHP props of a Vue renderer in a shallow ref, to replace them without deeply proxying them, and those of a Svelte renderer in Svelte 5's reactive state in the `.svelte.js` entry.
- Validate browser-provided arguments and authorize operations inside the PHP methods a renderer calls through `utilities.$wire`; pass `utilities` as a prop to a React, Vue, or Svelte component that calls PHP.
- Expect Vite builds not to check types; set up type checking separately.
- Use `update()` to apply PHP configuration while preserving local UI state, and never render Blade, Livewire, or Alpine components inside the renderer's `host`, whose contents Livewire does not manage.
- Expect changing `getRenderer()` to replace the renderer and changing `getRendererConfiguration()` to update it in place; when mounting is asynchronous, Filament delivers the latest props when it completes, or disposes the instance if the widget was removed.
- Make your initial UI exist when your mount function returns: Filament awaits the mount function before revealing the renderer, but does not wait for effects, asynchronous descendants, data fetching, or Suspense to finish, and a rendered fallback counts as initial UI; you own the resources created before returning the lifecycle methods, including their cleanup if initialization fails.
- Use `destroy()` to unmount the framework and release listeners, observers, timers, and subscriptions, stopping DOM work immediately, since Filament does not wait for asynchronous cleanup before remounting; cancel or order overlapping asynchronous updates in the renderer.
- Override `getLoadingPlaceholder()`, not `placeholder()`, to customize the renderer loading UI of a widget using `HasJsRenderer`: overriding Livewire's `placeholder()` does not replace it; return a Blade view or an `Htmlable` containing trusted HTML (or `null` for the default), kept decorative and noninteractive, since Filament renders it outside the Livewire-ignored `host`, hides it from assistive technologies, and leaves it visible if the Async Alpine download fails.
- Expect Filament to log the error, dispose the renderer, and replace its contents with an accessible error message when importing, mounting, or updating fails (reload or remount to retry); clean up resources allocated before a mount function throws inside that mount function, since Filament has not received an instance to dispose yet.
- Include the shared `filament-widgets::js-widget` view in a custom `$view` of a widget using `Filament\Widgets\Concerns\HasJsRenderer` to keep the renderer, since a custom view replaces the default output and does not mount the renderer automatically; never wrap that include in another `<x-filament-widgets::widget>` or `<x-filament::section>`, and when replacing it entirely, handle the widget layout and any renderer integration in the custom view.
- Build a plugin widget's renderer as an ES module registered as a published JavaScript asset rather than using the host application's Vite manifest; return its published URL from `getRenderer()` with `FilamentAsset::getScriptSrc()`, publish it with `php artisan filament:assets`, keep the module's default export, and publish any imported chunks and styles too.
- Return only trusted JavaScript in a `Filament\Support\RawJs` mount function, and never interpolate user input into it.

---

## Project Conventions

### Replace the default dashboard

> Extends: [Overview](#overview)

- Pass an empty array to the panel's `->widgets([])`, with `->discoverWidgets()` for your own widgets, instead of keeping `AccountWidget` and `FilamentInfoWidget`.

### Gate every data widget through a permission

> Extends: [Overview](#overview)

A widget without its own gate is shown to every user who can open the page that hosts it, and a gate checked only when the page lists its widgets lets a mounted widget keep serving data after the user loses access.

- Gate every widget that reads application data on the permission of the data it draws: leave it out of the page's `getWidgets()` when the user may not see it, and check the same permission with `abort_unless(..., 403)` in both the widget's `mount()` and `hydrate()`; never rely on the host page's gate.

### Keep widgets thin

> Extends:
>
> - [Overview](#overview)
> - [Stats overview widgets](#stats-overview-widgets)

- Compute a widget's numbers in a helper class, never inline in the widget.
- Set `$pollingInterval` to the data's real change rate, never the 5-second default: `null` when the data changes only on an explicit rebuild, so a poll never fetches more often than the value can change.

### Take each stat's details from its data

> Extends: [Stats overview widgets](#stats-overview-widgets)

- Build each `Stat` from the data its helper returns, and call `->description()`, `->color()`, `->chart()`, and `->chartColor()` only when that data provides a value; never fill one with a placeholder or a fallback color.
