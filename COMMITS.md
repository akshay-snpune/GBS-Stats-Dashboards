# Conventional Commits Guide

This project strictly follows the [Conventional Commits](https://www.conventionalcommits.org/) specification.

## Format

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

## Types

| Type | Description |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `docs` | Documentation only changes |
| `chore` | Changes to build process or auxiliary tools |
| `test` | Adding or updating tests |
| `build` | Changes that affect the build system or external dependencies |

## Scopes

### Backend
- `backend` - General backend changes
- `api` - API routes and endpoints
- `models` - Data models and schemas
- `services` - Business logic services
- `database` - Database related changes

### Frontend
- `frontend` - General frontend changes
- `components` - UI components
- `views` - Page views
- `services` - API service layer
- `types` - TypeScript types/interfaces

### Project
- `repo` - Repository-level changes
- `config` - Configuration files
- `deps` - Dependencies

## Examples

```bash
# Initial commits
chore(repo): initialize project structure
feat(backend): scaffold FastAPI application
feat(backend): define statistics signatures and contracts
feat(backend): implement statistics aggregation service
feat(api): expose statistics and visualization endpoints
feat(frontend): scaffold Vue 3 dashboard
feat(frontend): implement charts, tables, and summary cards
docs: add API and frontend documentation

# Feature development
feat(backend): add time-series data aggregation
feat(api): expose new statistics endpoint
feat(frontend): add line chart component
feat(components): create KPI card component

# Bug fixes
fix(backend): resolve timezone handling in aggregation
fix(frontend): correct chart data binding

# Refactoring
refactor(services): extract aggregation logic
refactor(components): simplify chart props interface

# Documentation
docs(api): update endpoint documentation
docs(backend): add service layer docstrings

# Testing
test(backend): add aggregation service tests
test(frontend): add component unit tests
```

## Breaking Changes

Use `!` or `BREAKING CHANGE:` footer for breaking changes:

```bash
feat(api)!: change statistics endpoint response format

BREAKING CHANGE: Response format changed from array to paginated object
```

## Commit Order for Initial Scaffold

1. `chore(repo): initialize project structure`
2. `feat(backend): scaffold FastAPI application`
3. `feat(backend): define statistics signatures and contracts`
4. `feat(backend): implement statistics aggregation service`
5. `feat(api): expose statistics and visualization endpoints`
6. `feat(frontend): scaffold Vue 3 dashboard`
7. `feat(frontend): implement charts, tables, and summary cards`
8. `docs: add API and frontend documentation`
