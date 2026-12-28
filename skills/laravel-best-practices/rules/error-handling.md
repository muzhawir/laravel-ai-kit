# Error handling best practices

## Choose where to report and render exceptions

Laravel supports exception-specific methods and centralized handler callbacks. Follow the pattern the project already uses.

Exception methods keep behavior beside the exception definition:

```php
class InvalidOrderException extends Exception
{
    public function report(): void
    {
        // Send the exception to a custom reporter.
    }

    public function render(Request $request): Response
    {
        return response()->view('errors.invalid-order', status: 422);
    }
}
```

Centralized callbacks in `bootstrap/app.php` keep the application's exception policy together:

```php
->withExceptions(function (Exceptions $exceptions) {
    $exceptions->report(function (InvalidOrderException $e) {
        // Send the exception to a custom reporter.
    });
    $exceptions->render(function (InvalidOrderException $e, Request $request) {
        return response()->view('errors.invalid-order', status: 422);
    });
})
```

An exception's `report()` method suppresses Laravel's default reporting unless it returns `false`. A report callback allows default reporting unless it returns `false` or is chained with `stop()`. Use `ShouldntReport` or `dontReport()` only for an exception that is an expected outcome, never for a failure. By contrast, returning `false` from a `render()` method or render callback defers to Laravel's default rendering.

## Mark exceptions the handler should not report

Implementing `ShouldntReport` prevents Laravel's exception handler from reporting that exception type and keeps the policy visible on the class. It does not prevent application code from logging the exception explicitly.

Every failure must be logged or reported. Reserve `ShouldntReport` for an exception that is an expected outcome the user already sees (e.g. a business rule refusing the request), never for a failure of the application, a dependency, or background work.

```php
class PodcastAlreadyPublishedException extends Exception implements ShouldntReport {}
```

## Throttle high-volume exception reports

A failing integration can flood logs or error tracking. Configure `throttle()` with a `Limit` result to rate-limit a flood of the same exception report. Throttling drops reports, and every failure must leave a trace: key the limit so that distinct failures (separate exception classes, tenants, or integrations) never share it, and do not sample with a `Lottery`, which drops reports at random, the first one included.

## Prevent duplicate reports of one exception instance

Enable `dontReportDuplicates()` when the same exception object may pass through multiple `report($exception)` calls. It deduplicates by object identity, not by exception class or message.

## Define JSON rendering for API routes

By default, Laravel uses request content negotiation to decide whether to render an exception as JSON. If the application's API contract requires JSON regardless of the `Accept` header, define that policy explicitly for the relevant routes.

```php
$exceptions->shouldRenderJsonWhen(function (Request $request, Throwable $e) {
    return $request->is('api/*') || $request->expectsJson();
});
```

## Add context to exception classes

Attach structured data to an exception through `context()`. Laravel merges that data into the exception's log context when the handler reports it. Add internal record keys and state, never secrets or personal data.

```php
class InvalidOrderException extends Exception
{
    public function context(): array
    {
        return ['order_id' => $this->orderId];
    }
}
```
