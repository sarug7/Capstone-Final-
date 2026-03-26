## Summary
<!-- What does this PR do? One or two sentences. -->

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] New CMS adapter
- [ ] Refactor / cleanup
- [ ] Documentation update
- [ ] CI/CD change

## Changes Made
<!-- List the key changes -->
-
-

## Testing
- [ ] JS syntax check passes (`node -e "new Function(...)"`)
- [ ] Python tests pass (`pytest api/tests/ -v`)
- [ ] Tested in browser (Chrome / Firefox)
- [ ] CMS integration tested (if applicable) — CMS: ___

## CMS Adapter Checklist (if adding a new adapter)
- [ ] `buildPayload()` includes all engagement data fields
- [ ] `buildSchemaFields()` returns correct field mapping
- [ ] `push()` uses real `fetch()` / `cmsReq()` — no mock `delay()`
- [ ] `publish()` implemented
- [ ] `testConnection()` calls a real read endpoint
- [ ] Config fields documented in `docs/CMS_INTEGRATION.md`
- [ ] Payload example added to `docs/SCHEMA.md`
- [ ] `/payload/{cms}` route tested in FastAPI

## Screenshots (if UI change)
<!-- Add before/after screenshots -->

## Related Issues
<!-- Closes #xxx -->
