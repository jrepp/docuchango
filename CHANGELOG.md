# CHANGELOG

<!-- version list -->

## v1.21.0-rc.4 (2026-12-09)

### Documentation

- **rfc-003**: Register FMT-013 heading spacing finding
  ([`b6ae8e6`](https://github.com/jrepp/docuchango/commit/b6ae8e6af12284e7a080b5d9aa4ebb58caad6439))

### Features

- **validate**: Add opt-in strict heading spacing check and autofix (FMT-013)
  ([`64ab45e`](https://github.com/jrepp/docuchango/commit/64ab45e6818035325f2b8bbdc590d5d9908e1db4))

### Testing

- **findings**: Add FMT-013-heading-spacing acceptance fixture
  ([`5b59fd8`](https://github.com/jrepp/docuchango/commit/5b59fd81600d67a6281be9bae846f38c38e74479))


## v1.21.0-rc.3 (2026-12-09)

### Bug Fixes

- **validate**: Address PR review feedback on nested lanes, generic schema, and code masking
  ([`6255c17`](https://github.com/jrepp/docuchango/commit/6255c17ebc0dd03a6e04d9327683b4f285546a79))

- **validate**: Respect require_frontmatter: false in fixer and backticked index links
  ([`fcd73cc`](https://github.com/jrepp/docuchango/commit/fcd73cc6caec4e1bfc7b58acedfe9a07fda9e725))

### Code Style

- Apply ruff formatting to test_document_indexes.py
  ([`c04a498`](https://github.com/jrepp/docuchango/commit/c04a4987912601668f2d01cb137f6ac506c2a549))


## v1.21.0-rc.2 (2026-12-08)

### Bug Fixes

- **links**: Recognize /user-guide/ and /plans/ Docusaurus plugin routes
  ([`a4e82b0`](https://github.com/jrepp/docuchango/commit/a4e82b0672490a3b3cb36dd7ec89e72b89661fcb))


## v1.21.0-rc.1 (2026-12-07)

### Bug Fixes

- **validate**: Scan a file once when a doc_types folder is the docs root
  ([`e3fe716`](https://github.com/jrepp/docuchango/commit/e3fe716566d135f89a4cd2659ff07370ecba23ef))

### Features

- **validate**: Add semantic record, layout and pinned-link rules (REC-001..006, STR-001..003,
  LNK-012)
  ([`04b7e2a`](https://github.com/jrepp/docuchango/commit/04b7e2a0c77469b88c39eced0c80a2bc1644b42c))

### Testing

- **findings**: Add fixtures for REC-001..006, STR-001..003, LNK-012
  ([`b305d3d`](https://github.com/jrepp/docuchango/commit/b305d3d20068c2104d24fa596d67bf2c3438b86d))


## v1.20.0 (2026-11-15)

### Chores

- **deps**: Bump pypa/gh-action-pypi-publish
  ([`ba2741b`](https://github.com/jrepp/docuchango/commit/ba2741b4ce84e992248a1e7746be8204f5599faf))

- **deps**: Bump setuptools
  ([`9fe52cd`](https://github.com/jrepp/docuchango/commit/9fe52cd01fc99c7c5412229446c4f97f2c6cce43))


## v1.20.0-rc.2 (2026-10-22)

### Bug Fixes

- **validate**: Address TRC-001/TRC-003 table and scope review findings
  ([`1d86323`](https://github.com/jrepp/docuchango/commit/1d863232b91053970ced16a6705277462100db03))

- **validate**: Declare RFC scope with `implements`; harden TRC-001..005
  ([`d565e85`](https://github.com/jrepp/docuchango/commit/d565e853a312d53712b66c9b647388c0d1cf3e97))

- **validate**: Harden TRC-001..005 ranges, scope, and multi-mode lanes
  ([`4ecfa0a`](https://github.com/jrepp/docuchango/commit/4ecfa0a899525cfdecf5ede9c1443b495e0427f2))

- **validate**: Scope TRC-001/004/005 references and deferrals
  ([`8bd286d`](https://github.com/jrepp/docuchango/commit/8bd286debc98546ddcf3dd18102fa062f6db37ba))

### Documentation

- **templates**: Use one Requirement: keyword to link criteria to requirements
  ([`bb0e913`](https://github.com/jrepp/docuchango/commit/bb0e9132df092d87eb843c6622a63e9e8be02cfb))

### Features

- **templates**: Add evidence-based review and change maintenance guidance
  ([`989b573`](https://github.com/jrepp/docuchango/commit/989b573a85bec81350ad546c2daad5f08d7c607d))

- **templates**: Connect requirements to acceptance criteria and verification
  ([`d5d1ae1`](https://github.com/jrepp/docuchango/commit/d5d1ae15a853f1df749fc047d8f1cfa6cef9a246))

- **traceability**: Add example ladder and guide support
  ([`a6ad9d4`](https://github.com/jrepp/docuchango/commit/a6ad9d459faf7aa315604c96b065d999cb0c1ad9))

- **validate**: Add opt-in requirement traceability checks (TRC-001..005)
  ([`9dba3bd`](https://github.com/jrepp/docuchango/commit/9dba3bd4df29ada4e35f5d647b871dabdf7471df))


## v1.20.0-rc.1 (2026-10-16)

### Bug Fixes

- Preflight wiki ancestors and preserve LF output
  ([`9f7370a`](https://github.com/jrepp/docuchango/commit/9f7370a4012bbf5e606bbc390d4d2454229775c1))

- Reject planned wiki bundle file and ancestor collisions
  ([`f105350`](https://github.com/jrepp/docuchango/commit/f105350353a6ceb648911192ec06b56d87448171))

- Reject wiki symlinks and preserve FM-010/RD-001 folder ownership
  ([`5b9d75e`](https://github.com/jrepp/docuchango/commit/5b9d75e2a535f7e707eb07a9014187b6e426c927))

### Features

- Add opt-in wiki bootstrap and filesystem acceptance tests
  ([`6407a38`](https://github.com/jrepp/docuchango/commit/6407a386c95e9322f464b9c1f2fdedd3ea9afee8))

- Overlay existing docs layouts with focused wiki routes
  ([`950b03f`](https://github.com/jrepp/docuchango/commit/950b03fee0d3da6bd5ddf9c89142f5ce1a9e10aa))


## v1.19.1 (2026-10-09)


## v1.19.1-rc.3 (2026-10-09)

### Bug Fixes

- **fixes**: Skip leading blank lines in the FM-006 raw date lookup
  ([`5c7d322`](https://github.com/jrepp/docuchango/commit/5c7d3221306f379ba66e0a9962d566d1e2ae1d7b))

- **validate**: Use the shared frontmatter span in CB-001 and RD-001
  ([`d977f47`](https://github.com/jrepp/docuchango/commit/d977f47ba1db1463703f61850b29e4c2696cb5d2))


## v1.19.1-rc.2 (2026-10-09)

### Bug Fixes

- **fixes**: Accept frontmatter delimiters of three or more dashes (FM-007)
  ([`b75a35e`](https://github.com/jrepp/docuchango/commit/b75a35e7baed7f20683837d907674fd15b36d6c2))

- **fixes**: Accept whitespace-suffixed frontmatter delimiters (FM-007)
  ([`1128369`](https://github.com/jrepp/docuchango/commit/1128369c88b637093373bea2c83aa8bf4fe7b444))

- **fixes**: Close frontmatter only on a column-zero delimiter (FM-007)
  ([`7624e56`](https://github.com/jrepp/docuchango/commit/7624e56c68a68bbaec5630059b6926541128134f))

- **fixes**: Keep CRLF and report BOM removal in standalone fixers
  ([`89332c3`](https://github.com/jrepp/docuchango/commit/89332c31493d0b8579591ce66dd8c24062195258))

- **fixes**: Keep FM-007 created insertion inside the frontmatter
  ([`02bd34f`](https://github.com/jrepp/docuchango/commit/02bd34f0258ee6d7cbcd125d5063bb5a5c46d69d))

- **fixes**: Keep the final newline when FM-008 rewrites tags
  ([`5aa6c56`](https://github.com/jrepp/docuchango/commit/5aa6c56c83a5bc5284802accf7bd09653b6f568c))

- **fixes**: Prefix the non-string tag removal message with FM-008
  ([`809febc`](https://github.com/jrepp/docuchango/commit/809febcdb10aa41758338097a15c78b4053c7cd0))

- **fixes**: Read the raw FM-006 date line from the frontmatter block
  ([`677527b`](https://github.com/jrepp/docuchango/commit/677527b39fbe8483a2c080d10a03bb67ba17b5cf))

- **validate**: Scan documents in sorted order
  ([`53883f8`](https://github.com/jrepp/docuchango/commit/53883f876bf0c892f52a9f8a64e375e5fb9ab4e9))

### Documentation

- **validate**: Propose read-only validate by default
  ([`80f1bae`](https://github.com/jrepp/docuchango/commit/80f1baece13e75449af7da13886a92d9dc3d9429))


## v1.19.1-rc.1 (2026-09-18)

### Bug Fixes

- **release**: Generate readable notes from landed changes
  ([`ccc8692`](https://github.com/jrepp/docuchango/commit/ccc86928accd7aa557a1cb051450b93a98ac4295))

### Documentation

- **release**: Record RC staging and automated publishing policy
  ([`5152297`](https://github.com/jrepp/docuchango/commit/5152297acc6d46f402171b7c45ef06ac15944db5))


## v1.19.0 (2026-09-17)

### Chores

- **deps**: Pin nltk to patched upstream commit for GHSA-8mgp-746c-j5xp
  ([`a451930`](https://github.com/jrepp/docuchango/commit/a451930ffb53b87ba8da6ed14eee09ae9985ce1c))


## v1.19.0-rc.19 (2026-09-16)


## v1.19.0-rc.18 (2026-09-16)

### Features

- **validate**: Implement MDX-010 by wiring the MDX escape fixer into Phase 1
  ([`5f3b2c8`](https://github.com/jrepp/docuchango/commit/5f3b2c8b905c88479518753be33d29a19346ef7e))


## v1.19.0-rc.17 (2026-09-15)

### Features

- **validate**: Implement LNK-010 internal link rewrite
  ([`c0c148c`](https://github.com/jrepp/docuchango/commit/c0c148ce0adb33dd71c0cc3e5edd9aa3010541fa))


## v1.19.0-rc.16 (2026-09-15)


## v1.19.0-rc.15 (2026-09-15)

### Features

- **validate**: Implement FM-011 date format check
  ([`c943806`](https://github.com/jrepp/docuchango/commit/c9438065603d05715cbc126f0cf05c2a5e206b8c))


## v1.19.0-rc.14 (2026-09-15)

### Bug Fixes

- **config**: Resolve legacy document folders under docs_roots
  ([`ab461ed`](https://github.com/jrepp/docuchango/commit/ab461ed6ebd3f89d399838ab95d7c02445620bae))

### Features

- **validate**: Implement FMT-011 blank-line collapse fix
  ([`fbd143c`](https://github.com/jrepp/docuchango/commit/fbd143c8340801c1da5034c6f3c79005f7aadddf))


## v1.19.0-rc.13 (2026-09-15)

### Bug Fixes

- **release**: Refresh uv.lock in the release commit
  ([`8178402`](https://github.com/jrepp/docuchango/commit/817840244b438174b9e2fec2bc2af28996d25bdc))


## v1.19.0-rc.12 (2026-09-15)

### Features

- **validate**: Implement FM-010 project_id match check and placeholder fix
  ([`cc703d8`](https://github.com/jrepp/docuchango/commit/cc703d8f298520297466fe66dd4ca693a0ee8fec))

### Testing

- **frontmatter**: Type the FM-010 project_id test helper for mypy
  ([`a703e15`](https://github.com/jrepp/docuchango/commit/a703e15dc2dfdba4ea036f804fa260bb7ab34290))


## v1.19.0-rc.11 (2026-09-15)

### Features

- **validate**: Implement FMT-010 line ending detection and fix
  ([`84dc931`](https://github.com/jrepp/docuchango/commit/84dc9319ac315d022f70f78b05ef7340caa23681))


## v1.19.0-rc.10 (2026-09-15)

### Bug Fixes

- **fixes**: Derive frontmatter doc type from configured schema
  ([#83](https://github.com/jrepp/docuchango/pull/83),
  [`6f70b3a`](https://github.com/jrepp/docuchango/commit/6f70b3aa5c193f5cc26ddb5911161d17095cd37e))

### Testing

- **readability**: Add RD-001 sub-project fixture cases
  ([`e74085f`](https://github.com/jrepp/docuchango/commit/e74085f144bc90f88bc2830fcbc9edab4b215f9a))


## v1.19.0-rc.9 (2026-09-15)


## v1.19.0-rc.8 (2026-09-15)

### Bug Fixes

- **validate**: Honor sub-project readability configuration
  ([#82](https://github.com/jrepp/docuchango/pull/82),
  [`46e9809`](https://github.com/jrepp/docuchango/commit/46e98094489b00e119e33b4efd3f9ebbfca184e6))


## v1.19.0-rc.7 (2026-09-15)

### Bug Fixes

- **fixes**: Replace whole block scalar when updating frontmatter fields
  ([#81](https://github.com/jrepp/docuchango/pull/81),
  [`769348a`](https://github.com/jrepp/docuchango/commit/769348a13fe5abec06140da995c0813eb923a454))

- **validate**: Exit nonzero when no documents are scanned
  ([#87](https://github.com/jrepp/docuchango/pull/87),
  [`2434dbe`](https://github.com/jrepp/docuchango/commit/2434dbebbc7ba4ed63036b9fdbe50ba77eec5ee2))


## v1.19.0-rc.6 (2026-09-15)


## v1.19.0-rc.5 (2026-09-15)

### Bug Fixes

- **cli**: Resolve --path/--repo-root before comparing to discovered paths
  ([`c1a502a`](https://github.com/jrepp/docuchango/commit/c1a502a299f29582c4179ed9aa5cd8abc2e6eb85))

### Testing

- Cover relative and symlinked --path/--repo-root for CLI commands
  ([`1e80ea6`](https://github.com/jrepp/docuchango/commit/1e80ea667779e12c11f6e401d065fce06400dc40))


## v1.19.0-rc.4 (2026-09-15)

### Documentation

- Correct dry-run and CI claims in the bootstrap guide
  ([`4fa1bfd`](https://github.com/jrepp/docuchango/commit/4fa1bfd596f6a66ef6c1a4ffe96c17997972c38c))

- Correct scanning, schema, and index claims in configuration guide
  ([`cba6128`](https://github.com/jrepp/docuchango/commit/cba612811f4131c84913dc521dd722a1e98721c2))

- Document structure.scan_subfolders
  ([`8053642`](https://github.com/jrepp/docuchango/commit/8053642a891d3a9a6f592290608a3b013989c22c))

- Fix README claims about fixes, CI, and Python support
  ([`c3e7bad`](https://github.com/jrepp/docuchango/commit/c3e7badfd3b6b159ada1442e8d26aec9c177e9e3))

- Narrow validation reference to match actual fix and check behavior
  ([`a2b1411`](https://github.com/jrepp/docuchango/commit/a2b1411f4a15cad928bcd15abcc373d628503a13))

- Update stale invalid-status example in prd-001
  ([`a93e5e6`](https://github.com/jrepp/docuchango/commit/a93e5e620fd5148708f19748dcf10826864e60ef))

### Features

- **config**: Add structure.scan_subfolders to opt into scanning nested docs
  ([`615e0b6`](https://github.com/jrepp/docuchango/commit/615e0b62267aa1fd48e9730ec96a9d7ae7256dcc))

### Testing

- Cover CONFIGURATION.md and VALIDATION_REFERENCE.md for stale CLI references
  ([`2be933d`](https://github.com/jrepp/docuchango/commit/2be933d4ccaf68cacc5e08621db20f7055055195))

- Cover scan_subfolders config and flip ID-011 to Implemented
  ([`2891232`](https://github.com/jrepp/docuchango/commit/28912328ef5b716c545c4f6f338c6f5e83a9c895))


## v1.19.0-rc.3 (2026-09-15)

### Bug Fixes

- **cli**: Resolve --repo-root before validating and label dry-run fixes as fixable
  ([`57f691c`](https://github.com/jrepp/docuchango/commit/57f691c7e5f36d2e3f8f9cdf17fac5b30761a096))

### Chores

- **deps**: Bump nltk to 3.10.3 and add a dev dependency group
  ([`c40b834`](https://github.com/jrepp/docuchango/commit/c40b834302d886efe58ac7d376a0ecd244a5bf61))

### Documentation

- Point the rfc-003 validator checklist at the regression fixtures
  ([`e7e6da7`](https://github.com/jrepp/docuchango/commit/e7e6da707000cdfa06553526e9ac43f57e362f92))

### Testing

- Add fixture-driven finding regression harness
  ([`2e52c29`](https://github.com/jrepp/docuchango/commit/2e52c29eba1a7945b8698b342f9eb05f7564ddeb))

- Add xfail fixtures for the planned FM-010 and FMT-010 checks
  ([`f017399`](https://github.com/jrepp/docuchango/commit/f0173996197c246dc6ed8a982e61205c081334a1))

- Make the MDX-001 fixture hold across the MDX check rework
  ([`a071116`](https://github.com/jrepp/docuchango/commit/a0711168923cbd4c2b8a389eff09b88154e31854))

- Update finding fixtures for the Rejected status and the reworked link and MDX checks
  ([`7b84045`](https://github.com/jrepp/docuchango/commit/7b840458b8410bd999a3d5a29372bde0b2e7721d))


## v1.19.0-rc.2 (2026-09-15)

### Bug Fixes

- **validator**: Address PR review feedback
  ([`c74fe8d`](https://github.com/jrepp/docuchango/commit/c74fe8d90343dd6d10c3060c728f3b5de01ffd8e))

- **validator**: Address second review round
  ([`fb6d442`](https://github.com/jrepp/docuchango/commit/fb6d442a991f0128143a53cfc08c41e97bbaff4e))

- **validator**: Correct false positives found in maintainer review
  ([`55068c6`](https://github.com/jrepp/docuchango/commit/55068c6fbbd45f4ef0550dc59b94c08d392a274b))

- **validator**: Eliminate validation false positives
  ([`108f554`](https://github.com/jrepp/docuchango/commit/108f554b224ae13042b8a72fe155857859dafd79))

### Chores

- **deps**: Bump nltk in the uv group across 1 directory
  ([`4fd374f`](https://github.com/jrepp/docuchango/commit/4fd374f690d4d26affa7369506b52d170897685f))

- **deps**: Bump setuptools in the uv group across 1 directory
  ([`0a14006`](https://github.com/jrepp/docuchango/commit/0a14006ec65c267caf2ea7eb121b976924c5f132))

### Code Style

- Fix ruff format/lint and mypy for validator changes
  ([`e7fa018`](https://github.com/jrepp/docuchango/commit/e7fa0180f0bfdbd03fbb95b345702b584f7285e4))

### Documentation

- Add validator roadmap with finding IDs
  ([`9d0a371`](https://github.com/jrepp/docuchango/commit/9d0a3715a23c67192af78f8fff1cf5c1d2d2d0b2))

- Align agent guide frontmatter examples with the schemas
  ([`54bfb45`](https://github.com/jrepp/docuchango/commit/54bfb451a51171301044c09533e240e19fb990f4))

- Align every ADR/RFC status enumeration with the schema
  ([`f9edb00`](https://github.com/jrepp/docuchango/commit/f9edb00ec2c6b4cbaa9821da761f5e2d13537433))

- Correct claims flagged in PR review
  ([`c545334`](https://github.com/jrepp/docuchango/commit/c545334c5ac52103408bab8447e72f3148440dda))

- Format heading test
  ([`baaa53a`](https://github.com/jrepp/docuchango/commit/baaa53ac7e5c5c8adc0bae6db9c05bed88ab800e))

- Name every status enumeration in the FM-002 registry row
  ([`9e6acf8`](https://github.com/jrepp/docuchango/commit/9e6acf8c951b86a6e08ad0ec778715e70f99aecc))

- Refresh onboarding and simplify the introduction
  ([`ea055bf`](https://github.com/jrepp/docuchango/commit/ea055bf41fe3dd910ac2e82544847be327a16408))

- Update README logo image
  ([`c0c2e4c`](https://github.com/jrepp/docuchango/commit/c0c2e4c51ec82962da3c290a9ae15a4bef0b993a))

- Update the validation reference for the reworked checks
  ([`7430624`](https://github.com/jrepp/docuchango/commit/74306242c68d4fb42736120942732f548b3b5be4))

- Update the validator registry for the reworked link and MDX checks
  ([`9b2ca2f`](https://github.com/jrepp/docuchango/commit/9b2ca2f0f9bdd163701d2fff22d86a29ae68dd5d))


## v1.19.0-rc.1 (2026-09-14)

### Bug Fixes

- Preserve static asset link extensions
  ([`362c7ec`](https://github.com/jrepp/docuchango/commit/362c7ec4c543731ea913d8ee35d97e598bb8298e))

### Continuous Integration

- Add Python 3.15 support
  ([`4fe7fe7`](https://github.com/jrepp/docuchango/commit/4fe7fe7170ee13e21cd306e91169201cdb32e992))

- Add rc release channel and restore release assets
  ([`d74a07e`](https://github.com/jrepp/docuchango/commit/d74a07e4044976864a3ed003eaaaf841af51d1c1))

- Make main the rc channel and promote to stable by dispatch
  ([`56ea487`](https://github.com/jrepp/docuchango/commit/56ea4870c6dbba8a1ea8f14ec0666f07ae295ed1))

### Documentation

- Add docuchango docs-cms content
  ([`fe07fff`](https://github.com/jrepp/docuchango/commit/fe07ffffd9a8cc2a657c31027f250d8b0eea875e))

### Features

- Contain docs project config paths
  ([`1d59938`](https://github.com/jrepp/docuchango/commit/1d5993865a9c09a36ad6db05124512e58f1a9e5e))

- Publish indexed static asset site
  ([`e9d32b0`](https://github.com/jrepp/docuchango/commit/e9d32b0f4d07485f33bab9c1bc4ea3c775845be3))

### Testing

- Cover local link target edge cases
  ([`918abf2`](https://github.com/jrepp/docuchango/commit/918abf2d4794ffbcb8ea46b8971d67935faee0e2))

- Cover quality pass edge cases
  ([`b140b4a`](https://github.com/jrepp/docuchango/commit/b140b4aa4e431d7af2ba1e1df3b1de6f0228255e))

- Enable readability paragraph extraction coverage
  ([`6efc857`](https://github.com/jrepp/docuchango/commit/6efc857ea405eadb8cff3d300313457b82ef9a26))


## v1.18.1 (2026-05-27)

### Chores

- Align template docs and formatting
  ([`b4034ee`](https://github.com/jrepp/docuchango/commit/b4034ee31dec081e683e6678aca1495e473a9a5c))


## v1.18.0 (2026-05-26)


## v1.0.0 (2026-05-26)

- Initial Release

## v1.17.2 (2026-05-26)

### Bug Fixes

- Keep frontmatter compatible with python 3.9
  ([`f56f70f`](https://github.com/jrepp/docuchango/commit/f56f70f2bebf0dbd4be53ed9a5ae3e6615796e3e))

### Chores

- Audit dependency releases
  ([`2b5c5b7`](https://github.com/jrepp/docuchango/commit/2b5c5b728275523cb4649e34eaa8a1b9838bad10))

- Drop python 3.9 support
  ([`bee475b`](https://github.com/jrepp/docuchango/commit/bee475be9917c71393c402620d8e07e0b53318bc))

- Sync lockfile package version
  ([`a8dbbe7`](https://github.com/jrepp/docuchango/commit/a8dbbe75127ee6933e373a021079a405944e6479))


## v1.17.1 (2026-05-25)

### Bug Fixes

- Restore main CI checks
  ([`9f732a1`](https://github.com/jrepp/docuchango/commit/9f732a112ee57209c55dcc8bfb15889b568526b9))


## v1.17.0 (2026-05-25)

### Features

- Add configurable naming standards for document files
  ([`1d793ab`](https://github.com/jrepp/docuchango/commit/1d793ab3cc014bc8193bb2132fb7997d42f49460))


## v1.16.0 (2026-05-23)

### Code Style

- Satisfy ci lint checks
  ([`a1d9844`](https://github.com/jrepp/docuchango/commit/a1d98443b1aae26e65434351bfc1c2017e519998))

### Continuous Integration

- Publish docs project schema
  ([`fbe2452`](https://github.com/jrepp/docuchango/commit/fbe24521081f326f78d6966d65909d20dc739fe8))

### Documentation

- Simplify project config authoring
  ([`50c49b0`](https://github.com/jrepp/docuchango/commit/50c49b0859168283bc3477b4f192714515288bc3))

### Features

- Support sub-project docs configs
  ([`2d9dfe2`](https://github.com/jrepp/docuchango/commit/2d9dfe26a07af8127c8abbb1cf62402d9f813ed6))

### Testing

- Cover sub-project config failures
  ([`2ade43c`](https://github.com/jrepp/docuchango/commit/2ade43c52984722ebc38b8ab9d8ca9ca107074d5))


## v1.15.0 (2026-05-23)

### Bug Fixes

- Apply ruff formatting to validator.py and test_document_indexes.py
  ([`83d11a3`](https://github.com/jrepp/docuchango/commit/83d11a34b919aa835f7506a236a56a2b2c6e6118))

### Features

- Validate document indexes
  ([`1a317b0`](https://github.com/jrepp/docuchango/commit/1a317b0db450c01fed9a6893d52b28fda523aa7a))


## v1.14.0 (2026-04-26)

### Code Style

- Format id compression module
  ([`89ac573`](https://github.com/jrepp/docuchango/commit/89ac573fedabb87f74a56eca16e772f2616af8f4))

### Features

- Compress document ids
  ([`96511fb`](https://github.com/jrepp/docuchango/commit/96511fb7196fba4bdb5972abd6ebc27c9eaac4c0))


## v1.13.0 (2026-04-25)

### Bug Fixes

- **validation**: Support plain markdown generic lanes
  ([`456fd07`](https://github.com/jrepp/docuchango/commit/456fd07b1f5e256d9038effdf4469c4b85487e8a))

### Chores

- Sync CMS document metadata and uv lock
  ([`cdc2056`](https://github.com/jrepp/docuchango/commit/cdc2056cadb5c4abfa8711731a271e5186818d5b))

### Documentation

- Align CLI docs with current validate workflow
  ([`8842f87`](https://github.com/jrepp/docuchango/commit/8842f8754216dac0c8d98f50b623a5a24f691d79))

### Features

- **config**: Support mixed monorepo doc schemas
  ([`f2f6566`](https://github.com/jrepp/docuchango/commit/f2f6566e14beb3276910dddbb1c39ec83a22a688))

### Testing

- Fix docs regression import ordering
  ([`367b123`](https://github.com/jrepp/docuchango/commit/367b123f9ae24b80b48fa00a8f9c65019f2ce434))


## v1.12.3 (2026-04-04)

### Bug Fixes

- Apply ruff formatting to yaml utils
  ([`5351f3a`](https://github.com/jrepp/docuchango/commit/5351f3af0772872672c0fc04568481206bfd5dda))

- Preserve immutable created frontmatter timestamps
  ([`d909749`](https://github.com/jrepp/docuchango/commit/d9097491c8e9b2c084578ebbd01c719dbda3dbc9))

- Preserve legacy timestamps during created migration
  ([`c03dbcf`](https://github.com/jrepp/docuchango/commit/c03dbcf5be24fed57843b9d6ec56ae6a96ff1d84))


## v1.12.2 (2026-03-09)

### Bug Fixes

- Address code review feedback on PR #49
  ([`ba8dd5d`](https://github.com/jrepp/docuchango/commit/ba8dd5dff847211f59940fca253da73437392d86))

- Consistent unquoted date formatting in YAML frontmatter
  ([`78a4b34`](https://github.com/jrepp/docuchango/commit/78a4b34e352be5d8c8db6467f8c691ad1d5371f0))

- Preserve frontmatter field order and formatting during round-trip
  ([`7529f2b`](https://github.com/jrepp/docuchango/commit/7529f2b4bcf38b7e9e9bdc149eda924b35e2a527))


## v1.12.1 (2026-02-04)

### Bug Fixes

- Use UTC timezone instead of local for timestamp conversion
  ([`c94f0e7`](https://github.com/jrepp/docuchango/commit/c94f0e7d35792926a106a275668b6ab7d42d1223))

### Chores

- Remove updated field from templates and documents
  ([`79cd6b7`](https://github.com/jrepp/docuchango/commit/79cd6b75117d8d9ec6aa4e2373aeff75c6143b62))


## v1.12.0 (2026-01-27)

### Features

- Remove updated field from timestamps bulk operation
  ([`fa1a23e`](https://github.com/jrepp/docuchango/commit/fa1a23e2f2a8edfbfe76713159ef3aa62573b994))


## v1.11.0 (2026-01-27)

### Features

- Migrate command removes updated and date fields
  ([`36ac902`](https://github.com/jrepp/docuchango/commit/36ac90293ccc4d680c9f1ad4574a491845c56f1d))

- Normalize created field to datetime format from git
  ([`8502ec3`](https://github.com/jrepp/docuchango/commit/8502ec3780b879fc97029a14d21f9d7b46e2ff33))

### Refactoring

- Remove updated field from frontmatter schemas
  ([`08ba76b`](https://github.com/jrepp/docuchango/commit/08ba76b9a8790a1ec72e006cbc4a98f4fd3ddd39))


## v1.10.0 (2026-01-27)

### Bug Fixes

- Correct deciders field comment in ADR template
  ([`df009f2`](https://github.com/jrepp/docuchango/commit/df009f2ef9acb586a225ed1cb1254526109cb655))

- Resolve lint and formatting issues
  ([`6b89bc2`](https://github.com/jrepp/docuchango/commit/6b89bc2b7a29fedfb54db1b6cec93c49eca3c4aa))

### Features

- Add bulk command group with update, timestamps, and migrate commands
  ([`9c41b4e`](https://github.com/jrepp/docuchango/commit/9c41b4e03e2d6d8dacc13a539160d20f079646b8))

- Update ADR schema to use created/updated instead of date
  ([`f7ee03f`](https://github.com/jrepp/docuchango/commit/f7ee03f2217f9125b88719e2635ef6aeb924043e))

- Use ISO 8601 datetime format for created/updated fields
  ([`b41bd59`](https://github.com/jrepp/docuchango/commit/b41bd591dec523328b46948e1e1e247c94416b23))

### Refactoring

- Remove deprecated project-specific modules
  ([`9b85b83`](https://github.com/jrepp/docuchango/commit/9b85b838977826d14486402940cad479f88e3bf4))

### Testing

- Add comprehensive tests to improve code coverage
  ([`27d118b`](https://github.com/jrepp/docuchango/commit/27d118bd01a63fb5af4012bcc9fbc9a3926732f7))


## v1.9.0 (2026-01-26)

### Features

- Add trailing whitespace removal to code block fixer
  ([`f1cc256`](https://github.com/jrepp/docuchango/commit/f1cc25671cbcf210cd1abd4f555f6ac7a0586691))


## v1.8.0 (2026-01-26)

### Bug Fixes

- Implement fix all command to actually apply fixes
  ([`384bca4`](https://github.com/jrepp/docuchango/commit/384bca43d9b1751520a23921b93a6d008b21fdbd))

- Remove duplicate type annotation for seen_files
  ([`574a3e3`](https://github.com/jrepp/docuchango/commit/574a3e3c56e96868732536e9aa20fd0c232b2cfd))

- Scan docs-cms subdirectory for documentation files
  ([`a1ffbe4`](https://github.com/jrepp/docuchango/commit/a1ffbe45324855ef6d77ceb8696b017a0bdbadba))

### Code Style

- Format code with ruff
  ([`28d73ff`](https://github.com/jrepp/docuchango/commit/28d73ff76be21dfc78116ec58ecb0ea315485fa9))

### Features

- Validate command now applies fixes by default
  ([`da0a37f`](https://github.com/jrepp/docuchango/commit/da0a37f04d7a339e23dfda6eddae1df92d3fbe61))

### Refactoring

- Remove fix command group, integrate fixes into validate
  ([`2b858be`](https://github.com/jrepp/docuchango/commit/2b858befc30a5ea314843aa94e9141248fc3b508))

- Remove test command, simplify validation output
  ([`4713409`](https://github.com/jrepp/docuchango/commit/4713409a38f1a4b3ddc7e30dee23f410f8f0edfe))

### Testing

- Add validation test showing fixes and issues with file paths
  ([`b693572`](https://github.com/jrepp/docuchango/commit/b69357276ce2ca6b39ee08f8689c5a2865e27204))


## v1.6.4 (2025-11-17)

### Bug Fixes

- Expand test_required_fields_basic to test all doc types
  ([`6867481`](https://github.com/jrepp/docuchango/commit/68674810816aa690e00305f3f5d4d3af07966eec))


## v1.6.3 (2025-11-17)

### Bug Fixes

- Address PR #34 code review feedback
  ([`e5e6b47`](https://github.com/jrepp/docuchango/commit/e5e6b473dc2852fc15cd70649c14b4e6e87053ff))


## v1.6.2 (2025-11-17)

### Bug Fixes

- Address PR #34 code review feedback
  ([`3ac25b5`](https://github.com/jrepp/docuchango/commit/3ac25b5edd76424f12f2629d27a9231f75df69da))


## v1.6.1 (2025-11-17)

### Bug Fixes

- Address CI lint failures
  ([`7fb89fb`](https://github.com/jrepp/docuchango/commit/7fb89fb4f42aeefaf323857205d86e7cc9960445))

- Address PR review feedback
  ([`755da5c`](https://github.com/jrepp/docuchango/commit/755da5cf9aeaad5113ed0b42c84bffd90cd18d43))

- Improve error messages for unclosed code fences (issue #31)
  ([`2ca205d`](https://github.com/jrepp/docuchango/commit/2ca205d93bd7b64a1ba09a8daa7d6c2af9fc9026))

### Code Style

- Apply ruff formatting
  ([`d6dc507`](https://github.com/jrepp/docuchango/commit/d6dc507903e39ddf129cc42d367eeed9ed4f3f7f))


## v1.6.0 (2025-11-16)

### Features

- Comprehensively enhance all document templates
  ([`dd7a71d`](https://github.com/jrepp/docuchango/commit/dd7a71d9bed5a98281e9cb71a9fc9e274897ccef))


## v1.5.0 (2025-11-16)

### Bug Fixes

- Address PR #33 code review comments
  ([`fe87734`](https://github.com/jrepp/docuchango/commit/fe8773490aff526b2d329e081e944229af66b829))

- Python 3.9/3.10 compatibility for ISO 8601 timestamps
  ([`9f2da99`](https://github.com/jrepp/docuchango/commit/9f2da990aff0e1511fded31f5d1dda4ff53544b8))

- Relax mypy type checking for CLI and test files
  ([`a5b3f78`](https://github.com/jrepp/docuchango/commit/a5b3f782de5eec697fbdcdd026eb5e7c8baf0475))

- Remove unused type: ignore comments from validator
  ([`0bbcbc8`](https://github.com/jrepp/docuchango/commit/0bbcbc8957ff4ed805ee0a2afbf072459a091b02))

- Resolve all xfail tests and enhance documentation
  ([`d940745`](https://github.com/jrepp/docuchango/commit/d940745748629a6b848f64c7686a7c2c8b05bd09))

- Resolve CI lint and test failures
  ([`f89cdb1`](https://github.com/jrepp/docuchango/commit/f89cdb138ec48dce9ff7d5bb9ac98efb6e4aef8c))

- Restore necessary type: ignore for error iteration
  ([`ccdc25d`](https://github.com/jrepp/docuchango/commit/ccdc25da20f50f6b7bdd159404182899881eb82c))

### Code Style

- Apply ruff formatting to fix CI lint failures
  ([`aff09a0`](https://github.com/jrepp/docuchango/commit/aff09a0667d32bfccca17e698bb5aa5f5cb1458d))

### Features

- Add 'fix list' command to show all available fixes
  ([`e78e9e9`](https://github.com/jrepp/docuchango/commit/e78e9e92e5228e8f8a844ccced22fdb6de1ce5f3))

- Add auto-fix for frontmatter issues (status, dates, missing fields)
  ([`18f2185`](https://github.com/jrepp/docuchango/commit/18f21859a08dbf9496da1ee10ed8b04cdd1df44b))

- Add high-probability frontmatter auto-fixes (tags, whitespace, required fields)
  ([`4cb7078`](https://github.com/jrepp/docuchango/commit/4cb7078e37454ba3e966333a787b0540ab7306ea))

- Add timestamp updates and bulk frontmatter operations
  ([`326eef1`](https://github.com/jrepp/docuchango/commit/326eef1c9dd6dcdc64537cb8f40f95b9aa83d70a))

- Enhance ADR template with comprehensive structure and guidance
  ([`34a8160`](https://github.com/jrepp/docuchango/commit/34a8160ef288207ac92fe47ba2a825960b1bf8c3))

### Refactoring

- Standardize on frontmatter-only properties in templates
  ([`4e2c614`](https://github.com/jrepp/docuchango/commit/4e2c614813f1fedccfa2c50647f53fa0bb0e356b))

### Testing

- Add comprehensive edge case tests for all fixes (122 tests)
  ([`9b08f6a`](https://github.com/jrepp/docuchango/commit/9b08f6a490421baae369f8d6db05e654e1082c9e))


## v1.4.0 (2025-11-16)

### Bug Fixes

- Address PR feedback and resolve CI failures
  ([`b4f2661`](https://github.com/jrepp/docuchango/commit/b4f2661eca1c7e2275dee22c389eabd98711081a))

- Remove type annotation to avoid circular import
  ([`44aafca`](https://github.com/jrepp/docuchango/commit/44aafca6fb907a9f0b1aa769ddba4c6e916809e1))

- Resolve mypy errors in test_validator_skips_without_textstat
  ([`4996469`](https://github.com/jrepp/docuchango/commit/499646980b68b8deb6c3b608ea1c936d4aad02a2))

- Resolve ruff lint errors in test files
  ([`d545274`](https://github.com/jrepp/docuchango/commit/d545274ed497da625d898ad800376e82cf1b4e32))

### Code Style

- Apply ruff formatting
  ([`b421195`](https://github.com/jrepp/docuchango/commit/b421195ce424f37dccfcd828b98b8e3f876fe339))

- Apply ruff formatting to test files
  ([`27d7e9a`](https://github.com/jrepp/docuchango/commit/27d7e9a7a1e8aa5f4fa3b8569976fed3787efda3))

### Documentation

- Add comprehensive readability feature documentation
  ([`b9956ba`](https://github.com/jrepp/docuchango/commit/b9956ba8e5225f70a7d32e184c9d2ba5fd537e7b))

### Features

- Add document readability scoring using textstat library
  ([`7b6d0cc`](https://github.com/jrepp/docuchango/commit/7b6d0ccb156b0df7b5ea8cd31155a221aea6c0f8))

- Add readability threshold configuration and validation tests
  ([`a58054d`](https://github.com/jrepp/docuchango/commit/a58054dde9e0324b2fe810415eb1f6f28a91bcea))

### Refactoring

- Address Copilot PR review feedback
  ([`cea9010`](https://github.com/jrepp/docuchango/commit/cea90100009f21e0a6c1568ed9a160fdcedf368a))

### Testing

- Add comprehensive readability feature tests
  ([`2110e73`](https://github.com/jrepp/docuchango/commit/2110e730a7a04a17c972cdeac937430119d18ab1))


## v1.3.6 (2025-11-06)

### Bug Fixes

- Resolve mypy unreachable code error in conftest.py
  ([`6bb57a9`](https://github.com/jrepp/docuchango/commit/6bb57a9dfb64997b19ae1bf26b11939fcda92101))

### Code Style

- Apply ruff formatting to test files
  ([`1629069`](https://github.com/jrepp/docuchango/commit/1629069ddd48f4c968d8b04a36f757d5847e5749))

### Refactoring

- Address code review feedback
  ([`fb131ea`](https://github.com/jrepp/docuchango/commit/fb131ea5fa65456dcdf06b058698176ce7c8b60f))

### Testing

- Improve test coverage from 49.53% to 60.78% (+116 tests)
  ([`a768fc1`](https://github.com/jrepp/docuchango/commit/a768fc187c87d34179ef4546f4f6fcfd70d3ca69))


## v1.3.5 (2025-11-06)

### Bug Fixes

- Resolve critical bugs with 100% failure rates
  ([`e0269a2`](https://github.com/jrepp/docuchango/commit/e0269a205ff2dd7d3336c080b798702eda124356))

- Resolve lint errors
  ([`fd88b99`](https://github.com/jrepp/docuchango/commit/fd88b992e4a16d6274e30dc324baf39aaa047a20))

### Refactoring

- Move yaml import to top of file
  ([`8821b39`](https://github.com/jrepp/docuchango/commit/8821b392558fa6f884ee735278cf4363c0809bf5))


## v1.3.4 (2025-11-06)

### Bug Fixes

- Resolve encoding, regex, and string replacement bugs
  ([`c0898a0`](https://github.com/jrepp/docuchango/commit/c0898a032a0ffba85bfaff5f72b216ec9d6357be))

- Resolve lint errors in tests
  ([`fd5e9ab`](https://github.com/jrepp/docuchango/commit/fd5e9abe8235b717f486d88f92a812f35cc3f2e9))

### Documentation

- Add comprehensive issues glossary to README
  ([`6763911`](https://github.com/jrepp/docuchango/commit/6763911e598922e0cfe4f61d32a240f8cc0b686f))

- Address code review feedback on glossary
  ([`083b873`](https://github.com/jrepp/docuchango/commit/083b8738521fce5bc6ba12ce7ff949cf7b5c36e2))

- Consolidate commands into Usage Examples section
  ([`f188bd0`](https://github.com/jrepp/docuchango/commit/f188bd0e7dd468a0c6c4e196e7e0d7eeb8480944))

- Improve Quick Start ordering and command descriptions
  ([`0718e28`](https://github.com/jrepp/docuchango/commit/0718e284aff95f4f1a13dd0eeb3ee5074faa5c56))

- Rename section to Document Schema (frontmatter)
  ([`05dfe3b`](https://github.com/jrepp/docuchango/commit/05dfe3bc7e5a850fb97ea9b06203e15c83e22d64))

- Update README with pip installation, PyPI badge, and detailed frontmatter schema
  ([`a4ab206`](https://github.com/jrepp/docuchango/commit/a4ab206c9d7e03e0f0ee2ee5f4bbe8db23d39f4c))

### Refactoring

- Address code review feedback
  ([`db93581`](https://github.com/jrepp/docuchango/commit/db935810b5b894d52d8bdcfa6bda0033dbc83f97))

### Testing

- Add comprehensive tests for bug fixes
  ([`1f70c21`](https://github.com/jrepp/docuchango/commit/1f70c21a7f46acdd0e297a0546591cc84eb583cf))


## v1.3.3 (2025-11-04)

### Bug Fixes

- Integrate --fix flag into validate command for automatic issue resolution
  ([`6dd68a4`](https://github.com/jrepp/docuchango/commit/6dd68a40a0e510d74fcb3fe82b61b6b4834e4a0b))

- Resolve lint issues
  ([`2ea8acf`](https://github.com/jrepp/docuchango/commit/2ea8acfd99c681f924e59027d4969cb6d90fbd0e))

### Code Style

- Apply ruff formatting to test_validate_fix_integration.py
  ([`b40204d`](https://github.com/jrepp/docuchango/commit/b40204d086142d08eafbdcad2e1a3bd932d6cf34))

### Refactoring

- Address code review feedback
  ([`aa1b88f`](https://github.com/jrepp/docuchango/commit/aa1b88f56d03eee44c4873ed1c5ea91c6dbf4061))


## v1.3.2 (2025-11-03)

### Bug Fixes

- Improve code quality and fix several issues
  ([`0f5da60`](https://github.com/jrepp/docuchango/commit/0f5da6043b7c169c32c083155aaa2ede65f3ff74))

### Refactoring

- Optimize dependencies and separate concerns properly
  ([`a3c667d`](https://github.com/jrepp/docuchango/commit/a3c667d160a8a79b0d20c0220c784ba3ca3d1515))

- Remove unused testing utilities and their dependencies
  ([`669c8bf`](https://github.com/jrepp/docuchango/commit/669c8bfdaa55ea0b0b0f948d55572fb814b52bb0))


## v1.3.1 (2025-10-30)

### Bug Fixes

- Auto-populate version from package metadata
  ([`322cd8b`](https://github.com/jrepp/docuchango/commit/322cd8be0b080084087a064c6cdd40167d42be86))


## v1.3.0 (2025-10-29)

### Bug Fixes

- Add type annotations to fix mypy errors
  ([`09ae633`](https://github.com/jrepp/docuchango/commit/09ae633e4007eff7210df22fa806cef9b1cf1fcd))

### Code Style

- Fix ruff formatting issues
  ([`40be174`](https://github.com/jrepp/docuchango/commit/40be174f57715072ce5fdc7b972777c7fed308b2))

- Fix ruff lint errors
  ([`41c2676`](https://github.com/jrepp/docuchango/commit/41c26765c90bc1b5f24b1b0dbdeb6576aaff26de))

### Features

- Add init command to scaffold docs-cms structure
  ([`37d7ba1`](https://github.com/jrepp/docuchango/commit/37d7ba1d75bdff6fc953cbafdfe40bebb9237ddc))

### Testing

- Add comprehensive test suite for init command
  ([`995f25c`](https://github.com/jrepp/docuchango/commit/995f25cbbe066964404324b46da1497c137d8e83))


## v1.2.0 (2025-10-29)

### Bug Fixes

- Address Copilot PR review feedback
  ([`6903dd0`](https://github.com/jrepp/docuchango/commit/6903dd00be26da232e238dfeb628663c1741a227))

### Features

- Add PRD document type and configurable folder scanning
  ([`d7e5b5e`](https://github.com/jrepp/docuchango/commit/d7e5b5e430401d6b2da87e628e93d5ab58efdb99))

### Testing

- Add comprehensive tests for DocsProjectConfig and PRD schemas
  ([`e56aec0`](https://github.com/jrepp/docuchango/commit/e56aec0a0ae5a71bf528a0087b668e019ec5bf71))


## v1.1.0 (2025-10-29)

### Features

- Add automatic PyPI publishing to release workflow
  ([`a16dcd9`](https://github.com/jrepp/docuchango/commit/a16dcd9ea8751621e534d2e3b48c78d915a3a8e2))


## v1.0.3 (2025-10-29)

### Bug Fixes

- Address code review feedback for safer changelog handling
  ([`539bb87`](https://github.com/jrepp/docuchango/commit/539bb873331769eb9c0f1a29495cc6c16fbaca39))

- Correct GitHub release creation in semantic-release workflow
  ([`2794d1e`](https://github.com/jrepp/docuchango/commit/2794d1ecd6c8528379a8dd2c0b9be57d2e4c31f8))


## v1.0.2 (2025-10-29)

### Bug Fixes

- Correct semantic-release build command for uv environment
  ([`552155a`](https://github.com/jrepp/docuchango/commit/552155a710367b8390f6d310a2a9ff17624be9c9))


## v1.0.1 (2025-10-29)

### Bug Fixes

- Correct GitHub release creation command in workflow
  ([`cc2e08c`](https://github.com/jrepp/docuchango/commit/cc2e08c216cccdc45c92d81dbb279b22a816002d))


## v1.0.0 (2025-10-29)

### Bug Fixes

- Address code review feedback
  ([`5eacc89`](https://github.com/jrepp/docuchango/commit/5eacc894ad9e46f6dd7894f14db3d1d161f03aec))

- Correct semantic-release command in workflow
  ([`c719290`](https://github.com/jrepp/docuchango/commit/c719290dd6b3f8fc18f26d7fb1d1ffdfb183de01))

- Use uv build command for semantic-release
  ([`75f9fd0`](https://github.com/jrepp/docuchango/commit/75f9fd0462322a5ecf71f5d294ae55620924dc3a))

### Documentation

- Add semantic release guidelines to agent instructions
  ([`021853b`](https://github.com/jrepp/docuchango/commit/021853b4265c0c2d65ee70a8d8b5bb4b97025ca8))

### Features

- Add python-semantic-release for automated versioning
  ([`3f7b2c3`](https://github.com/jrepp/docuchango/commit/3f7b2c3fd6f44e668b56ec8abd72194aad1ac82e))


## v0.1.2 (2025-10-27)


## v0.1.1 (2025-10-27)


## v0.1.0 (2025-10-27)

- Initial Release
