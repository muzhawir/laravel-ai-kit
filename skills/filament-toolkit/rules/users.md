---
name: users
description: "Rules for panel access, authentication features, multi-factor authentication, and multi-tenancy."
paths:
    - "app/Models/User.php"
    - "app/Providers/Filament/*PanelProvider.php"
    - "app/Filament/Auth/*.php"
references:
    - https://filamentphp.com/docs/5.x/users/overview.md
    - https://filamentphp.com/docs/5.x/users/multi-factor-authentication.md
    - https://filamentphp.com/docs/5.x/users/tenancy.md
---

# Users

## Overview

> References: https://filamentphp.com/docs/5.x/users/overview.md

- Import `Filament\Panel`, `Filament\Models\Contracts\FilamentUser`.
- Implement the `FilamentUser` contract on `App\Models\User` to let users access Filament in non-local environments, and return `true` from `canAccessPanel()` only for users allowed to access the given `$panel`: by default every `App\Models\User` can access Filament locally, and production needs these extra steps so only the correct users have access.
- Expect Filament by default to generate avatars from the user's name with ui-avatars.com, unless the user model has an `avatar_url` attribute; a `getFilamentAvatarUrl()` (contract `HasAvatar`) that returns `null` also falls back to ui-avatars.com, and `->defaultAvatarProvider()` swaps the service.
- Expect `->emailChangeVerification()` with `->profile()` to require users who change their email address from the profile form to verify the new address before they can log in with it: the database email address stays unchanged until the user clicks the link sent to the new address (valid for 60 minutes by default, or the number of minutes configured in `auth.verification.expire`), and the old address is sent a link to block the change.
- Use a cache store that supports Laravel's atomic locks for email change verification, and share the same cache store between all servers when the application runs on multiple servers, so verifying and blocking the same change cannot both succeed.
- Read the previous address from `getPreviousEmail()` of the `Filament\Auth\Events\EmailChangeVerified` event: it is no longer stored on the user model, including when a queued listener reloads the user.
- Expect `EmailChangeVerified` to be dispatched only when the new email address is saved to the database after the user verifies it: sending the verification email, blocking the change, saving an email address directly from the profile form, and a save that is cancelled or leaves the email address unchanged do not dispatch it.
- Expect the profile page to have no sidebar by default, so it stays accessible to users without tenants (the sidebar links are routed to the current tenant); pass `isSimple: false` to `->profile()` for the standard layout with a sidebar only when the panel does not use tenancy.
- Expect every password input in the authentication forms to be revealable by default; pass `false` to `->revealablePasswords()` for the panel, or call `->revealable(false)` on one field, to disable it.
- Remove `Authenticate::class` from the `->authMiddleware()` array, `->login()` and every other authentication feature, and the default `AccountWidget` from the `->widgets()` array (it reads the current user's data) to allow guests into a panel, and avoid components that expect a signed-in user (such as profiles and avatars): Filament expects authenticated users only by default.
- Change `User $user` to `?User $user` in a policy's `viewAny()` and `view()` methods and return `true` (or remove those methods) to give guests read access: Filament relies on model policies for access control when they are present.

## Multi-factor authentication

> References: https://filamentphp.com/docs/5.x/users/multi-factor-authentication.md

- Import `Filament\Panel`, `Filament\Auth\MultiFactor\App\AppAuthentication`, `Filament\Auth\MultiFactor\Email\EmailAuthentication`, `Filament\Models\Contracts\FilamentUser`.
- Never use a session-backed cache store with app authentication: the built-in providers keep challenge and replay-protection state in the application's default cache store, and each session has isolated cache state, so the same time-based one-time password could be accepted once in each session. Use an authoritative cache backend that shares this state between all sessions and, in a multi-server deployment, between every server, and keep the state available while its codes can be accepted.
- Expect the built-in providers to use an atomic cache lock only when the cache store supports one: locks reduce the chance that overlapping requests accept the same code while the lock lease remains valid, and without lock support sequential code reuse is still prevented but concurrent requests may accept the same code.
- Expect users to set up multi-factor authentication from their profile page: with `->profile()` enabled, Filament adds the setup UI elements to it automatically.
- Add a column for the secret (such as a nullable `text()` column `app_authentication_secret`) to the table of the panel's authenticatable model, implement `HasAppAuthentication` and use the `InteractsWithAppAuthentication` trait on the model, and pass `AppAuthentication::make()` to `->multiFactorAuthentication()` to enable app authentication.
- Expect users who lose access to their authentication app to be unable to sign in unless recovery codes are set up; to set them up, add a column for them (such as a nullable `text()` column `app_authentication_recovery_codes`), implement `HasAppAuthenticationRecovery` and use the `InteractsWithAppAuthenticationRecovery` trait on the model, and call `->recoverable()` on the `AppAuthentication` instance.
- Expect 8 recovery codes per user by default (`->recoveryCodeCount()`), and users to be able to regenerate them from their profile unless `->regenerableRecoveryCodes(false)` is set.
- Expect app codes to be valid by default within a `->codeWindow()` of `8` (4 minutes on either side of the generation time, 8 minutes in total).
- Add a boolean column (such as `has_email_authentication`, default `false`) to the authenticatable model's table, implement `HasEmailAuthentication` and use the `InteractsWithEmailAuthentication` trait on the model, and pass `EmailAuthentication::make()` to `->multiFactorAuthentication()` to enable email authentication.
- Expect email codes to expire after 4 minutes by default (`->codeExpiryMinutes()`).
- Return a string from the `->generateCodeUsing()` callback, which receives no arguments; use a cryptographically secure random source and return a six-digit code to match the challenge input (`null` restores the default generator).
- Expect users not to be required to set up multi-factor authentication by default; pass `isRequired: true` to `->multiFactorAuthentication()` to prompt them to set it up after they sign in, if they have not already done so.
- Make a custom provider's service generate codes with a cryptographically secure random source, store only a hash of each code, give codes a short expiry time, consume valid codes after verification, and rate-limit both delivery and verification attempts; the provider's verification operation follows these practices.
- Scope code storage and rate limits to the complete authentication principal, never only the user's model key or authentication identifier, which can belong to unrelated users across guards or user models; `Filament::getUserScopedAuthIdentifier($user)` gives an opaque identifier holding the active guard, the concrete user model class, and the authentication identifier.
- Bind a code generated for a login challenge to the current session, so a code issued for one browser's challenge cannot satisfy another; use a shared backend for code storage and rate limits when the application runs on multiple servers.
- Validate and consume codes atomically when the storage backend supports it (a database transaction with a row lock, an atomic compare-and-delete operation, or a cache lock); when work can outlive a lock lease, checking lock ownership and re-reading the stored state immediately before changing it rejects many stale operations, but only an atomic conditional mutation eliminates the final race after that check. Never let an older request delete a newer code or overwrite newer verification progress; without a suitable atomic primitive, still consume valid codes to prevent sequential reuse, knowing concurrent requests may both accept the same code.
- Store the timestep of the last accepted code in a time-based provider and only replace it with a newer timestep, so repeated and older codes are rejected and verification progress cannot move backwards.
- Return from the provider's `getId()` a stable identifier unique among the panel's MFA providers: Filament uses it to identify the provider and scope its form state.
- Use the `$user` argument of `isEnabled()`, never the currently authenticated user: the user is not authenticated yet when Filament prepares a login challenge.
- Expect the components returned by `getManagementSchemaComponents()` to be rendered on the user's profile page and, when multi-factor authentication is required, on the required setup page.
- Make the setup and disable actions of a code-sending provider (such as SMS) send a code, display a `OneTimeCodeInput`, verify the code through the service, and then persist the new enabled state.
- Put the scoped principal identifier into any temporary enrollment state passed between requests, encrypted action arguments included, and reject that state when it no longer matches the current user.
- Reject an invalid challenge through the validation of the components returned by `getChallengeFormComponents()`, which are shown after the user's password is verified: Filament completes authentication only when those components pass validation.
- Expect `beforeChallenge()` (contract `HasBeforeChallengeHook`) to be called more than once when the user switches between enabled providers; rate-limit code delivery by the scoped principal identifier and never invalidate an existing code when another code cannot be sent yet.
- Store phone numbers in a consistent format such as E.164, disable SMS authentication whenever a user's phone number changes so the new number must be verified, provide a secure account recovery process for users who lose their phone, and consider offering app authentication or security keys as stronger alternatives to SMS, which is vulnerable to SIM swapping.
- Set up a Livewire component that challenges a user outside the login page to use schemas, and use the `RestrictsFileUploadsToSchemaComponents` trait in it.
- Check `hasEnabledProviders()` before presenting a `MultiFactorChallenge` and again immediately before validating it: with no enabled provider, `getFormComponents()` returns no components and validating the empty form succeeds, so treat that state as a failed challenge; `getFirstEnabledProvider()` returns `null` when no provider is enabled.
- Put `getProviderPickerFormComponent()` and `getChallengeFormComponents()` in the same root schema when placing them separately, so the picker can find the selected provider's fields.
- Call the challenge's `beforeChallenge()` before filling and presenting the form when a provider needs work before its challenge (such as emailing a code): it runs the hook of the first enabled provider, and the generated provider picker runs the appropriate hook whenever the user switches provider.
- Check `isRateLimited()` before each challenge validation attempt and call `hitRateLimiter()` immediately before validation (calling `getState()` on the form), so the second factor cannot be brute forced; the rate limiter is shared with the login page's challenge and scoped to the authentication guard and user.
- Never treat a verified challenge as authentication or authorization of the protected operation: it only proves the signed-in user holds a factor currently registered against their account, so after validation succeeds reload any security-sensitive state and reauthorize the operation immediately before performing it.
- Expect Filament's login page to authenticate a user with an enabled provider only after the challenge succeeds, and users without an enabled provider to still sign in; require multi-factor authentication when they must configure one before accessing the panel.
- Enforce the needed challenges separately on every other login route or authentication path: Filament does not challenge users who arrive already authenticated through another part of the application, and requiring multi-factor authentication only enforces setup for them, not a new challenge.
- Expect `verifyRecoveryCode()` to prevent concurrent submissions using the built-in Eloquent storage from consuming the same recovery code or writing a stale list of codes (a database transaction with a `lockForUpdate()` row lock on the user's row, plus a per-user cache lock when the cache store supports atomic locks).
- Prevent concurrent updates in your own storage when overriding `getAppAuthenticationRecoveryCodes()` / `saveAppAuthenticationRecoveryCodes()`, and make `saveAppAuthenticationRecoveryCodes()` either persist the new state or throw an exception: silently ignoring a failed write can let a recovery code be reused.

## Multi-tenancy

> References: https://filamentphp.com/docs/5.x/users/tenancy.md

- Import `Filament\Panel`, `Filament\Actions\Action`, `Filament\Forms\Components\TextInput`, `Filament\Models\Contracts\FilamentUser`.
- Own the security of a multi-tenant application: Filament provides no guarantees about it, and tenancy implemented partially or incorrectly can expose one tenant's data to another.
- Stick to simple one-to-many tenancy (observers and global scopes, without Filament's tenancy) when each user belongs to only one tenant: Filament's tenancy implies users belong to many tenants and switch between them, and needing `->tenantMenu(false)` is a sign it does not suit the project.
- Implement `canAccessTenant()` of the `HasTenants` interface alongside `getTenants()` (which Filament uses to list the user's tenants) on the user model after setting `->tenant()`: it prevents users from accessing other tenants' data by guessing a tenant ID and putting it into the URL.
- Expect users without a tenant to be redirected to the tenant registration page (a page extending `Filament\Pages\Tenancy\RegisterTenant`, passed to `->tenantRegistration()`) when they visit the app after logging in.
- Expect the form fields of a tenant profile page (a page extending `Filament\Pages\Tenancy\EditTenantProfile`, passed to `->tenantProfile()`) to be saved directly to the tenant model.
- Expect `->requiresTenantSubscription()` to redirect users without an active subscription to the billing page from any part of the app; return `true` from a resource's or page's `isTenantSubscriptionRequired()` to require a subscription for that resource or page only, or `false` to exempt it from `->requiresTenantSubscription()`.
- Expect global search to include results from resources that require a subscription only when it is used on a page that also requires one (never on the tenant profile page, which never requires a subscription).
- Make the middleware returned by a custom `BillingProvider`'s `getSubscribedMiddleware()` redirect users without an active subscription to the billing page.
- Expect users to be able to switch between tenants through the tenant menu by default; `->tenantSwitcher(false)` keeps the tenant menu visible, showing the current tenant name and any custom menu items, but hides the list of other tenants.
- Expect Filament to guess the ownership relationship on the resource model (`team()` for a `Team` tenant) and the relationship on the tenant model (`posts()` for a `Post` resource) from Laravel conventions unless they are customized (the `ownershipRelationship` argument of `->tenant()`, or a resource's `$tenantOwnershipRelationshipName` or `$tenantRelationshipName`).
- Escape dynamic content with `e()` before including it in an `HtmlString` returned from `getFilamentName()`: only `Htmlable` tenant names are rendered as trusted HTML, and strings are rendered as text.
- Expect Filament to redirect a signing-in user to the first tenant returned from `getTenants()`, unless the user model implements `HasDefaultTenant` and returns another from `getDefaultTenant()`.
- Pass `isPersistent: true` to `->tenantMiddleware()` when the middleware must run on every request: by default it runs when the page is first loaded, not on subsequent Livewire AJAX requests.
- Expect `->tenantDomain('{tenant:domain}')` to register the global route parameter pattern `[a-z0-9.\-]+` for every `tenant` parameter in the application, which might conflict with other panels using tenancy or other routes using a `tenant` parameter; keep a valid domain host in the tenant's `domain` attribute.
- Expect every resource of a panel with tenancy to be scoped to the current tenant by default; set `protected static bool $isScopedToTenant = false` on a resource shared between tenants to disable tenancy for it, or call `Resource::scopeToTenant(false)` inside a service provider's `boot()` method or a middleware to opt in per resource with `$isScopedToTenant = true` instead.
- Expect the tenant global scope only on models with a tenant-aware resource in the current panel, and only while that panel is current and a tenant has been identified: it scopes the Eloquent queries that retain it, including the resource's list table and record URL binding (a record outside the current tenant returns a 404 through that binding). Add your own tenant constraints to queries made outside the panel or before tenant identification (such as in a service provider or early middleware), register tenant middleware when your middleware needs the current tenant (persistent when its restrictions must apply on subsequent Livewire requests), add additional global scopes to models without a tenant-aware resource (registered through persistent tenant middleware), and add explicit constraints to Laravel query builder queries, which do not apply model global scopes.
- Never treat tenant scoping as record authorization: implement `canAccessTenant()` to control which tenants a user may access and policies or explicit checks to restrict what they can do within a tenant, and add query restrictions for records that should not be listed or included in widget aggregates, since a table query does not filter each row through its `view()` policy.
- Pass only the scopes to remove to `withoutGlobalScopes([...])`: `withoutGlobalScopes()` without arguments also removes tenant isolation; use `withoutGlobalScope(filament()->getTenancyScopeName())` only when access across tenants is intended, and authorize that access separately.
- Enforce tenant and ownership restrictions and authorize models passed into relation managers, widgets, or modal table selects, a tenant registration page's `$tenant`, model properties you add, and models nested inside other public state before using them: only a resource page's record is re-resolved through the resource binding query on each Livewire request (with tenant scoping unless that query removes it), and Livewire's native restoration does not apply global scopes by default.
- Expect Filament to associate new records with the current tenant only for models with a tenant-aware resource in the current panel and a supported ownership relationship, once the tenant is identified (`BelongsTo` before insert, `BelongsToMany` attached after creation, never through relationships such as `BelongsToThrough`, `HasOneThrough`, or `HasManyThrough`); associate the tenant yourself in every other case, and never assume the tenant relationship is already populated in your own creation callbacks, especially for relationships associated after creation.
- Set the tenant relationship yourself when muting Eloquent model events or removing their listeners: automatic association depends on them; check both query scoping and record association before deploying.
- Use `->scopedUnique()` or `->scopedExists()` instead of Laravel's `unique` and `exists` rules when tenants need complete data separation: Laravel's rules do not query through the model, so they ignore global scopes including tenancy, and fail even on a soft-deleted record with the same value in another tenant.

---

## Project Conventions

None.
