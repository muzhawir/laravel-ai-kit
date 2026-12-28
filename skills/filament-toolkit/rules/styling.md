---
name: styling
description: "Rules for themes and CSS, CSS hooks, colors, and icons."
paths:
    - "resources/css/filament/**/*.css"
    - "app/Providers/Filament/*PanelProvider.php"
references:
    - https://filamentphp.com/docs/5.x/styling/overview.md
    - https://filamentphp.com/docs/5.x/styling/css-hooks.md
    - https://filamentphp.com/docs/5.x/styling/colors.md
    - https://filamentphp.com/docs/5.x/styling/icons.md
---

# Styling

## Overview

> References: https://filamentphp.com/docs/5.x/styling/overview.md

- Import `Filament\Panel`.
- Pass only trusted application configuration to `->colors()`: palette names, shade keys, and shade values are not sanitized for CSS and can inject additional declarations or rules into the global stylesheet if you pass unvalidated user content; map user selections to application-defined palettes, or strictly validate user-controlled input before passing it to `->colors()`, including values read from a database.
- Expect a function passed to `->colors()` to calculate the palette when the panel boots, rather than when the panel is configured, which suits a palette that depends on application state not available when configuring the panel.
- Expect fonts to be served from the Bunny Fonts CDN by default; pass the `provider` argument of `->font()` to use `Filament\FontProviders\GoogleFontProvider` (Google Fonts CDN) or `Filament\FontProviders\LocalFontProvider` with a `url` to a local stylesheet instead.
- Follow the printed manual instructions when `make:filament-theme` cannot configure the files automatically: add the theme's CSS file to the `input` array in `vite.config.js`, register it with `->viteTheme()` in the panel provider, then compile it with Vite, using the exact file path the command output gives, since it may vary depending on the panel's ID.
- Create a custom theme before using Tailwind CSS classes in your own Blade views, Livewire components, or PHP files: Filament's default compiled stylesheet only contains the styles needed for Filament's own UI components, so without a custom theme those classes are not applied.
- Add every directory where you use Tailwind classes as an `@source` directive in the theme's `theme.css`, then rebuild the theme.
- Expect `->themeSwitcher(false)` to keep dark mode active and only hide the theme switcher in the user menu, so Filament follows the default theme mode or the user's system preference; `->darkMode(false)` instead disables dark mode altogether.
- Expect `->darkMode(isForced: true)` to force dark mode regardless of the user's preference and hide the theme switcher; check it with `->isDarkModeForced()`, since `->hasDarkMode()` only checks whether dark mode is available and does not indicate the user's selected theme.

## CSS hooks

> References: https://filamentphp.com/docs/5.x/styling/css-hooks.md

- Try not to hack around a hook class you cannot find, since that might expose styling customizations to breaking changes in future releases; open a pull request to add the hook class instead.
- Use the `!important` modifier sparingly, since it makes styles difficult to maintain; prefixing only specific Tailwind classes with `!` inside `@apply` is less intrusive.
- Expect parts of the UI painted onto a `<canvas>` (chart widgets and the charts inside stats) not to be stylable with a hook class at all; style them through the CSS custom properties they expose instead.
- Use CSS hook classes wherever possible instead of publishing Filament's internal Blade views, which introduces breaking changes in future updates; when you do publish them, lock all Filament packages to a specific version in `composer.json` and update Filament manually by bumping it, testing the entire application after each update.

## Colors

> References: https://filamentphp.com/docs/5.x/styling/colors.md

- Import `Filament\Support\Facades\FilamentColor`, `Filament\Support\Colors\Color`.
- Call `FilamentColor::register()` from a service provider's `boot()` method or from middleware; when calling it from a service provider and the colors depend on objects initialized later in middleware, such as the currently authenticated user, pass a function, which is only called when the app is being rendered.
- Pass only trusted application configuration as the palette names, shade keys, and shade values of `FilamentColor::register()`, of a panel's `->colors()` method, or of a palette returned from a closure: they are not sanitized for CSS and are included in the global stylesheet, where malicious content can inject additional CSS declarations or rules; map user selections to application-defined palettes, or strictly validate user-controlled names, keys, and values before registration, since reading a value from the database or HTML-escaping it does not make it safe for CSS.
- Pass a non-Tailwind color as an array of shades from `50` to `950` in OKLCH format, or as a single hex or RGB value for Filament to attempt to generate a palette from.
- Check contrast in light and dark mode, including hover states, after customizing colors or component styles, and verify the rendered contrast of a custom color map with your palettes and backgrounds: shade selection uses fallback shades when a palette cannot meet the requested contrast (or a custom map's target), and does not guarantee accessibility for every custom palette or background.
- Avoid overriding solid buttons of pale palettes (such as yellow, amber, or lime), which may use a lighter background with dark text to preserve contrast, to always use white text without checking the resulting contrast.
- Customize how a component picks its shades by extending its class, overriding `->getColorMap()`, and binding the subclass through Laravel's container in a service provider's `register()` method.
- Build a `Filament\Support\View\Components\ColorMaps\ComponentColorMap` by calling `->slot()` once per output slot, then `->get()`.
- Configure at least one `->lightBackground()` and one `->darkBackground()` on a `Filament\Support\View\Components\ColorMaps\ButtonComponentColorMap`, chained in preference order.
- Always end the `->lightBackground()` candidates of a `ButtonComponentColorMap` with a pale-friendly candidate (typically `bg` around `400`): the last candidate doubles as the fallback when no candidate produces light text on its `bg`, so a pale palette with only vibrant-friendly candidates likely produces a dark-text-on-dark-bg button.
- Configure at least one `->lightSurface()` and one `->darkSurface()` on a `Filament\Support\View\Components\ColorMaps\IconButtonComponentColorMap`.
- Override the color-map behavior only for specific accessibility requirements (such as AAA compliance) or a design system that mandates different shade preferences; the defaults work for the overwhelming majority of palettes.

## Icons

> References: https://filamentphp.com/docs/5.x/styling/icons.md

- Import `Filament\Actions\Action`.
- Install a Blade Icons set before passing its icon names (such as `'iconic-star'`) to an icon method; only the Heroicons set is installed by default, available through the `Filament\Support\Icons\Heroicon` enum.
- Publish the Blade Icons configuration and uncomment the `default` set in the `sets` array of `config/blade-icons.php` before referencing custom SVGs from `resources/svg` as icons with the configurable `icon-` prefix (such as `'icon-star'`).
- Replace default UI icons with `FilamentIcon::register()` (`Filament\Support\Facades\FilamentIcon`) in the `boot()` method of a service provider, keyed by the icon alias that identifies each icon, with a Blade icon name or HTML (such as a `view()`) as the value.

---

## Project Conventions

### Register every custom panel color as a full shade ramp

> Extends: [Colors](#colors)

A single value goes through `Color::generatePalette()`, which keeps only its hue (its chroma decides only whether the ramp turns gray) and imposes its own lightness and chroma curve, so a deep color lands near `950` and shade `600`, the solid button background, turns washed out with dark text.

- Pass every custom panel color (a brand `primary`, an extra semantic color) as a full `50`–`950` shade array, never a single value.
- Anchor the ramp so `600` is the intended solid-button color.
- Keep each ramp in a named `private const` on the panel provider with a comment stating the anchor and why. Palette constants such as `Color::Blue` are already full ramps.
- Hex shade values are accepted in a shade array: `ColorManager::getColors()` converts every string shade through `Color::convertToOklch()`, which reads `#hex`, `rgb()` and comma-separated RGB. The official docs name OKLCH format, so re-check this conversion on each Filament upgrade.

### Register the Tailwind palettes the enums name

> Extends:
>
> - [Colors](#colors)
> - [Enum tricks](advanced.md#enum-tricks)

- Register every Tailwind palette an enum's `getColor()` may return with `FilamentColor::register()`, keyed by its Tailwind name (`'blue' => Color::Blue`), from one private method called in the panel provider's `boot()`.
- Return those palette names, or Filament's semantic names (`primary`, `success`, `danger`, `warning`, `info`, `gray`), from `getColor()`; never a name nobody registered.
