# Quick Add Format Reference

Todoist's quick add format allows creating tasks with attributes using natural language.

Use with `api.add_task_quick("...")`.

## Basic Task

```
Buy milk
```

## Due Date

```
Buy milk today
Buy milk tomorrow
Buy milk on Friday
Buy milk on 2026-01-31
Buy milk next week
```

## Priority

```
Buy milk p1
Buy milk !1     # Same as p1
Buy milk p4
Buy milk !!!!
```

## Labels

```
Buy milk @work @urgent
```

## Project

```
Buy milk #Shopping
```

## Recurring

```
Daily standup every day at 9am
Weekly review every Friday
Monthly report every 1st
Pay rent every month
```

## Examples

```
Meeting with team tomorrow @work p2
Call John on Friday @personal p1
Project deadline next week @urgent p4 #Work
Submit report every Friday @work p3
```

## Combined Format

Combine multiple elements:

```
Task content @label @label #project p1-p4 due string
```

## Resources

- [Quick Add Guide](https://todoist.com/help/articles/205432266)
