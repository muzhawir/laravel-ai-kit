# Migration best practices

## Generate migrations with Artisan

Use `php artisan make:migration` to generate the timestamped filename and migration structure, then add `declare(strict_types=1);` to the generated file.

```bash
php artisan make:migration create_posts_table
php artisan make:migration add_slug_to_posts_table
```

## Define foreign-key constraints deliberately

Use `constrained()` when its naming conventions and default actions match the relationship. Specify the table or delete behavior when they do not.

```php
$table->foreignId('user_id')->constrained()->cascadeOnDelete();
$table->foreignId('author_id')->constrained('users');
```

Do not add a duplicate single-column index without checking the database driver's treatment of foreign-key indexes and the indexes already created by the migration.

## Treat deployed migrations as immutable

After a migration has run in a shared or production environment, create a new migration for later changes. Editing the old file makes fresh installations differ from upgraded installations.

Treat a migration that has run on the development database the same way. Rerunning it needs a rollback or reset, and the development database holds the user's data: never run `migrate:rollback`, `migrate:refresh`, `migrate:fresh`, or `db:wipe` on it unless the user asks for that action. Add a new migration instead.

## Design indexes for real queries

Every filter, join, and sort on a table that grows must be served by an index. Choose which index from the query patterns, selectivity, write cost, and the database's ability to use composite indexes: one composite index often serves a filter and its sort together, so a column in `WHERE`, `ORDER BY`, or `JOIN` needs an index that covers it, not necessarily one of its own.

Declare each selected index in the schema migration that creates or changes the relevant table. Confirm each index in the database's query plan with production-like data. Avoid redundant indexes whose leading columns duplicate an existing index without serving a distinct query. See the database performance and advanced query rules for index selection and column-order guidance.

## Stage changes that affect existing rows

Adding a required or unique column to a populated table often needs multiple deployment-safe steps. Add a nullable column, deploy code that can handle both states, backfill existing rows in bounded chunks, then add the required constraint or index after the data is valid.

Do not assume this migration is safe on a populated table:

```php
$table->string('slug')->unique();
```

Large backfills usually work better as an observable, restartable command or job than inside a schema migration. Small deterministic data changes may be reasonable in a migration when you understand their locking, transaction, and deployment behavior.

## Define a default in one place

The database applies a default when it inserts a row, not when you instantiate a model. The same default written in the migration and in the model's `$attributes` is two definitions that drift apart. Define it once. When application code must observe the default before persistence, define it in the model's `$attributes` and leave the column without a default, so a writer that bypasses the model fails instead of silently receiving a value nobody gave.

```php
// Migration: required, no default
$table->string('status');

// Model: the single definition
protected $attributes = [
    'status' => 'pending',
];
```

## Make rollbacks honest

Every migration ships a working `down()` that restores the prior schema without losing data that existed before the change. A `down()` that cannot do so (e.g. it would drop a column that was already populated, or cannot restore transformed data) is destructive even if it is syntactically reversible, and makes the change one-way: that needs the user's explicit approval and a documented forward-only step. In production, prefer a forward-fix migration over a rollback.

## Keep migrations focused

Keep each migration small enough to reason about, deploy, and reverse. Separate long-running backfills from schema changes when the split reduces locks and supports phased deployment. Do not split related operations only to enforce a blanket separation between data definition and data manipulation.
