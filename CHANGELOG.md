## [3.3.0] - 2026-12-30

<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### Changes
* Add Contact Segments and the contacts list by @oshchyhol in https://github.com/mailtrap/mailtrap-python/pull/104


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v3.2.1...v3.3.0

## [3.2.1] - 2026-12-16

<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### Changes
* fix: return sandbox message bodies as text when the response is not JSON by @pcbeingused33 in https://github.com/mailtrap/mailtrap-python/pull/101
### Dependencies
* Bump https://github.com/python/black from 26.10.1 to 26.12.0 in the hooks group by @dependabot[bot] in https://github.com/mailtrap/mailtrap-python/pull/105

## New Contributors
* @pcbeingused33 made their first contribution in https://github.com/mailtrap/mailtrap-python/pull/101

**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v3.2.0...v3.2.1

## [3.2.0] - 2026-12-07

<!-- Release notes generated using configuration in .github/release.yml at main -->

## What's Changed
### Changes
* Add rejected_at to the thread message delivery by @piobeny in https://github.com/mailtrap/mailtrap-python/pull/96
* Add Subscription Topics and topic fields on campaigns, contacts, imports, suppressions, email logs and webhooks by @Rabsztok in https://github.com/mailtrap/mailtrap-python/pull/97
### Dependencies
* Bump the actions group with 3 updates by @dependabot[bot] in https://github.com/mailtrap/mailtrap-python/pull/99
* Bump the hooks group with 5 updates by @dependabot[bot] in https://github.com/mailtrap/mailtrap-python/pull/102


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v3.1.1...v3.2.0

## [3.1.1] - 2026-11-13

## What's Changed
* Add release workflow by @IgorDobryn in https://github.com/mailtrap/mailtrap-python/pull/94


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v3.1.0...v3.1.1

## [3.1.0] - 2026-11-09

## What's Changed
* Add SubAccountsApi.delete for DELETE /api/organizations/{id}/sub_accounts/{id} by @oshchyhol in https://github.com/mailtrap/mailtrap-python/pull/83
* Add Sandbox and Domain names; deprecate Testing, Inbox, SendingDomain by @Rabsztok in https://github.com/mailtrap/mailtrap-python/pull/92


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v3.0.0...v3.1.0

## [3.0.0] - 2026-10-29

## What's Changed
* Add marketing_stats_api for GET /api/marketing/stats by @Rabsztok in https://github.com/mailtrap/mailtrap-python/pull/89
* Drop Python 3.9 so CI runs on ubuntu-latest again by @Rabsztok in https://github.com/mailtrap/mailtrap-python/pull/90


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v2.11.0...v3.0.0

## [2.11.0] - 2026-10-07

## What's Changed
* run CI on pull requests by @oshchyhol in https://github.com/mailtrap/mailtrap-python/pull/84
* Add templates_api for the paginated /api/templates endpoints by @izikaj in https://github.com/mailtrap/mailtrap-python/pull/86
* Add inbound forward rules, forward outcomes, thread delivery and search by @mklocek in https://github.com/mailtrap/mailtrap-python/pull/85

## New Contributors
* @izikaj made their first contribution in https://github.com/mailtrap/mailtrap-python/pull/86

**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v2.10.0...v2.11.0

## [2.10.0] - 2026-08-31

## What's Changed
* MT-23076: support api token expiration in create and reset by @oshchyhol in https://github.com/mailtrap/mailtrap-python/pull/77

## New Contributors
* @oshchyhol made their first contribution in https://github.com/mailtrap/mailtrap-python/pull/77

**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v2.9.0...v2.10.0

## [2.9.0] - 2026-08-28

## What's Changed
* Add sending domain update and company info endpoints by @mklocek in https://github.com/mailtrap/mailtrap-python/pull/79
* Add tracking opt-outs and create-suppression endpoints by @mklocek in https://github.com/mailtrap/mailtrap-python/pull/80


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v2.8.0...v2.9.0

## [2.8.0] - 2026-08-14

## What's Changed
* MT-22401: Add Email Campaigns API by @Rabsztok in https://github.com/mailtrap/mailtrap-python/pull/74


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v2.7.0...v2.8.0

## [2.7.0] - 2026-08-04

## What's Changed
* MT-22678: Add search filter to contact lists get_list by @Rabsztok in https://github.com/mailtrap/mailtrap-python/pull/73
* Add Inbound Email API support by @mklocek in https://github.com/mailtrap/mailtrap-python/pull/75


**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v2.6.1...v2.7.0

## [2.6.1] - 2026-07-09

## What's Changed
* Release v2.6.0 by @IgorDobryn in https://github.com/mailtrap/mailtrap-python/pull/66
* MT-22022: Add webhook signature verification helper by @Rabsztok in https://github.com/mailtrap/mailtrap-python/pull/67
* Add draft-release workflow placeholder by @IgorDobryn in https://github.com/mailtrap/mailtrap-python/pull/68
* Implement draft-release workflow by @IgorDobryn in https://github.com/mailtrap/mailtrap-python/pull/69

## New Contributors
* @Rabsztok made their first contribution in https://github.com/mailtrap/mailtrap-python/pull/67

**Full Changelog**: https://github.com/mailtrap/mailtrap-python/compare/v2.6.0...v2.6.1

## [2.6.0] - 2026-05-14
* Add missing endpoints by @IgorDobryn in https://github.com/mailtrap/mailtrap-python/pull/65

## [2.5.0] - 2026-03-23

- Add optional `user_agent` parameter to `MailtrapClient` to set a custom User-Agent on all requests
- Add StatsApi with get, by_domain, by_category, by_email_service_provider, by_date endpoints
- Add `api_query_params` to `RequestParams` for automatic `[]` serialization of list query params
- Email Logs API: list logs (with filters & pagination) and get message by ID
- Fix PyPI project links, API documentation URLs, and default User-Agent repository URL

## [2.4.0] - 2025-12-04

- Fix issue #52: Update README.md using new guideline by @Ihor-Bilous in https://github.com/mailtrap/mailtrap-python/pull/55
- Fix issue #53: Add full usage in all examples by @Ihor-Bilous in https://github.com/mailtrap/mailtrap-python/pull/56
- Merge functionality and examples in Readme by @yanchuk in https://github.com/mailtrap/mailtrap-python/pull/57
- Fix issue #54: Add SendingDomainsApi, related models, tests, examples by @Ihor-Bilous in https://github.com/mailtrap/mailtrap-python/pull/58

## [2.3.0] - 2025-10-24

- Fix issue #24: Add batch_send method to SendingApi, add models by @Ihor-Bilous in https://github.com/mailtrap/mailtrap-python/pull/47
- Fix issue #42: Add GeneralApi, related models, examples, tests. by @Ihor-Bilous in https://github.com/mailtrap/mailtrap-python/pull/48
- Fix issue #41: Add ContactExportsApi, related models, tests and examples by @Ihor-Bilous in https://github.com/mailtrap/mailtrap-python/pull/49
- Fix issue #45: Add ContactEventsApi, related models, tests and examples by @Ihor-Bilous in https://github.com/mailtrap/mailtrap-python/pull/51

## [2.2.0] - 2025-09-18

- Potential fix for code scanning alert no. 1: Workflow does not contain permissions by @mklocek in https://github.com/railsware/mailtrap-python/pull/15
- Fix issue #29. Add support of Emails Sandbox (Testing) API: Projects by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/31
- Issue 25 by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/33
- Fix issue #18: Add api for EmailTemplates, add tests and examples by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/34
- Fix issue #19: Add ContactFieldsApi, related models, tests, examples by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/35
- Fix issue #20: Add ContactListsApi, related models, tests, examples by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/36
- Fix issue #21: Add ContactsApi, related models, tests, examples by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/37
- Fix issue #22: Add ContactImportsApi, related models, tests, examples by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/38
- Fix issue #23: Add SuppressionsApi, related models, tests and examples by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/39
- Fix issue #27: Add InboxesApi, related models, tests, examples. by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/40
- Fix issue #26: Add MessagesApi, releated models, examples, tests by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/43
- Fix issue #28: Add AttachmentsApi, related models, tests, examples by @Ihor-Bilous in https://github.com/railsware/mailtrap-python/pull/44

## [2.1.0] - 2025-05-12

- Add sandbox mode support in MailtrapClient
  - It requires inbox_id parameter to be set
- Add bulk mode support in MailtrapClient
- Drop support python 3.6 - 3.8
- Add support for python 3.12 - 3.13

## [2.0.1] - 2023-05-18

- Add User-Agent header to all requests

## [2.0.0] - 2023-03-11

- Initial release of the official mailtrap.io API client.
- This release is a completely new library, incompatible with v1.
- Send mails using the new Mailtrap Sending API.

## [1.0.1] - 2020-10-03

- Renamed to [Sendria](https://github.com/msztolcman/sendria). An SMTP server that makes all received mails accessible via a web interface and REST API.
