# Synchronization setup (review first)

Target: Aryan10Ben/DSA, standalone public repository, default branch main.

## Candidate extension review

- [LeetHub v2](https://github.com/arunbhardwaj/LeetHub-2.0): documents accepted LeetCode synchronization; GFG and history are not confirmed by its README.
- [CodeSync](https://github.com/f220b/codesync-extension): documents LeetCode and GFG synchronization plus LeetCode and Codeforces history import. It is an unpacked extension (v0.1.0 in the inspected manifest); this is not a security endorsement. Its source requests cookies, scripting, alarms, storage and request-modification permission, with host access to all three coding sites. Review a pinned revision, including background.js, options.js and content scripts before installing. Verify GitHub API requests function with the declared permissions. Do not install two extensions that write to the same repository.
- CodeSync documents storing the GitHub token locally in browser extension storage. If you choose it after review, create a fine-grained token limited to this repo, Contents read/write, short expiry; enter directly in the reviewed extension, not chat, shell history, or any repo. Revoke on any issue. Never provide session cookies to a third party.
- Verify logged-in LeetCode username is Aryan_10000. Verify the GFG username in the account UI and add the profile link only after confirmation. Codeforces synchronization is optional and should remain disconnected for initial testing.
- Linking CodeSync's LeetCode account reportedly initiates full history sync. Do NOT link it until explicitly approving historical import and reviewing publication rights and data scope. Use a private disposable test repository if evaluating the extension, and a real accepted submission by the owner. Do not grant permanent authorization before the review gate.
- Check platform terms, contest embargoes, and rights before publishing. Do not upload premium or restricted problem statements, employer assessment material, or third-party code. Both extensions may copy full statements; disable or modify statement export in a reviewed local version if needed. Prefer links and original notes.

## Verification and troubleshooting

After approval, submit an original solution through each platform, wait for the accepted verdict, inspect the uploaded source, language, problem identity, and commit author. Re-submit unchanged code and check that it does not create unnecessary commits. If authentication fails, revoke/renew the restricted token and re-link only the correct profile. If no file appears, inspect extension permissions, logs, site login, branch, repo access and current UI compatibility.

GitHub contribution eligibility requires commits authored with an account-associated email in the standalone repository on the default branch (or eligible gh-pages branch). GitHub can take up to 24 hours to display eligible contributions. Bot-generated dashboard commits are separate housekeeping, not user DSA work. See [GitHub contribution troubleshooting](https://docs.github.com/en/account-and-profile/how-tos/contribution-settings/troubleshooting-missing-contributions).

## Dashboard activation (separate approval)

Run python scripts/dashboard.py locally and python scripts/dashboard.py --check to verify freshness. The optional workflow lives outside .github/workflows so it is inactive. After review, copy workflows-review/dashboard.yml to .github/workflows/dashboard.yml. It reacts to archive code/metadata changes on main or manual dispatch; runs local unit tests, regenerates the index, and commits only if output changed. No scheduled jobs, external API, personal token, or solution execution. Concurrent pushes may cause a non-fast-forward failure; rerun manually rather than force push.
