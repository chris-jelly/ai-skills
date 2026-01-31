# Todoist Filter Language Reference

Todoist's filter language allows powerful task queries. Use with `api.filter_tasks(filter="...")`.

## Basic Filters

```
today
tomorrow
overdue
no date
```

## Date Filters

```
due:today
due:next 7 days
due:2026-01-31
```

## Priority Filters

```
p1      # Priority 1 (low)
p2      # Priority 2 (normal)
p3      # Priority 3 (urgent)
p4      # Priority 4 (very urgent)
```

## Project Filters

```
p:Project Name
p:My Project
```

## Label Filters

```
@urgent
@work
@important
```

## Boolean Operators

```
&       # AND
|       # OR
!       # NOT
```

## Examples

```
# Today or overdue tasks
today | overdue

# High priority tasks due today
(today | overdue) & p3

# Work tasks with urgent label
@urgent & p:Work

# Tasks NOT in a specific project
!p:Archived

# Complex query
((today | overdue) & @urgent) | p4
```

## Combining Filters

Use parentheses to group expressions:

```
(today | overdue) & @important
!(p:Archived | @reference)
```

## Additional Resources

- [Todoist Filter Guide](https://todoist.com/help/articles/205248842)
- [Advanced Filters](https://todoist.com/help/articles/205248843)
